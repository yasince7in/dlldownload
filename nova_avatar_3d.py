"""Export a procedural animated 3D avatar (GLB) from existing Nova motion.
Depth is monocular MediaPipe relative depth, not metric motion capture.
No facial rig, clothing simulation or photorealism.
"""
import argparse
import json
import math
from pathlib import Path
import struct
import subprocess

from nova_pose_preview import visible_pose, report

BONES=(
("left_upper_arm",11,13,.085,0),("right_upper_arm",12,14,.085,0),
("left_forearm",13,15,.065,1),("right_forearm",14,16,.065,1),
("left_thigh",23,25,.105,2),("right_thigh",24,26,.105,2),
("left_shin",25,27,.078,2),("right_shin",26,28,.078,2),
("left_foot",29,31,.07,3),("right_foot",30,32,.07,3),
("shoulders",11,12,.11,0),("pelvis",23,24,.12,2),
)
PALETTE=((.035,.50,.57,1),(.77,.46,.29,1),(.10,.16,.29,1),(.36,.55,.63,1))


def midpoint(a,b):return tuple((x+y)/2 for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))


def transform(a,b,r):
    delta=sub(b,a);length=math.sqrt(sum(v*v for v in delta))
    if length<1e-7:return hidden()
    x,y,z=(v/length for v in delta)
    if y<-.999999:q=(1.,0.,0.,0.)
    else:
        q=(z,0.,-x,1.+y)
        n=math.sqrt(sum(v*v for v in q));q=tuple(v/n for v in q)
    return midpoint(a,b),q,(r,length/2+r*.45,r)


def hidden():return (0.,0.,0.),(0.,0.,0.,1.),(0.,0.,0.)


def coordinates(frame,aspect):
    visible=visible_pose(frame)
    raw=(frame.get("pose") or [[]])[0]
    # x and y describe image-plane position; z is relative to the hip plane.
    # Use fixed image-space units so approaching the camera remains visible.
    return {i:((xy[0]-.5)*2*aspect,(.5-xy[1])*2,-raw[i][2]*2*aspect)
            for i,xy in visible.items() if len(raw[i])>=3 and math.isfinite(raw[i][2])}


def poses(p):
    shoulder=math.dist(p[11],p[12]) if 11 in p and 12 in p else .35
    k=min(1.8,max(.4,shoulder/.42))
    out=[transform(p[a],p[b],r*k) if a in p and b in p else hidden() for _,a,b,r,_ in BONES]
    if all(i in p for i in (11,12,23,24)):
        a=midpoint(p[11],p[12]);b=midpoint(p[23],p[24])
        t,q,s=transform(a,b,shoulder*.44)
        out.append((t,q,(s[0],s[1],s[0]*.60)))
    else:out.append(hidden())
    if 0 in p:
        center=midpoint(p[7],p[8]) if 7 in p and 8 in p else p[0]
        r=min(.25,max(.045,math.dist(p[7],p[8])*.65 if 7 in p and 8 in p else .11*k))
        out.append((center,(0.,0.,0.,1.),(r,r*1.20,r*.92)))
    else:out.append(hidden())
    return out


def sphere():
    # Unit sphere, no degenerate triangles at the poles.
    rings=10; sectors=16
    verts=[(0.,1.,0.)]
    for i in range(1,rings):
        theta=math.pi*i/rings
        for j in range(sectors):
            phi=2*math.pi*j/sectors
            verts.append((math.sin(theta)*math.cos(phi),math.cos(theta),math.sin(theta)*math.sin(phi)))
    verts.append((0.,-1.,0.));bottom=len(verts)-1
    tris=[]
    for j in range(sectors):
        nxt=(j+1)%sectors
        tris.extend((0,1+nxt,1+j))
        for i in range(rings-2):
            a=1+i*sectors+j;b=1+i*sectors+nxt
            tris.extend((a,b,a+sectors,b,b+sectors,a+sectors))
        a=1+(rings-2)*sectors+j;b=1+(rings-2)*sectors+nxt
        tris.extend((a,b,bottom))
    return verts,tris


def export(motion,video,output):
    motion,video,output=map(Path,(motion,video,output))
    if output.exists():raise FileExistsError(output)
    data=json.loads(motion.read_text());quality=report(data)
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-of","json",str(video)]))["streams"][0]
    aspect=info["width"]/info["height"]
    frames=[poses(coordinates(f,aspect)) for f in data["frames"]]
    names=[(b[0],b[4]) for b in BONES]+[("torso",0),("head",1)]
    if not any(any(any(s>0 for s in t[2]) for t in row) for row in frames):
        raise ValueError("No visible rig motion")
    buf=bytearray()
    g={"asset":{"version":"2.0","generator":"Nova procedural 3D v1"},
       "scene":0,"scenes":[{"nodes":list(range(len(names)))}],"nodes":[],"meshes":[],
       "materials":[],"bufferViews":[],"accessors":[],"animations":[{"name":"NovaMotion","samplers":[],"channels":[]}]}
    def accessor(vals,typ,code="f",bounds=False,target=None):
        width={"SCALAR":1,"VEC3":3,"VEC4":4}[typ]
        rows=[(v,) if typ=="SCALAR" else v for v in vals]
        while len(buf)%4:buf.append(0)
        offset=len(buf);payload=struct.pack("<"+code*(len(rows)*width),*(x for row in rows for x in row))
        buf.extend(payload)
        view={"buffer":0,"byteOffset":offset,"byteLength":len(payload)}
        if target:view["target"]=target
        g["bufferViews"].append(view)
        a={"bufferView":len(g["bufferViews"])-1,"componentType":5126 if code=="f" else 5123,
           "count":len(rows),"type":typ}
        if bounds:
            a.update(min=[min(r[i] for r in rows) for i in range(width)],
                     max=[max(r[i] for r in rows) for i in range(width)])
        g["accessors"].append(a);return len(g["accessors"])-1
    verts,indices=sphere()
    pos=accessor(verts,"VEC3",bounds=True,target=34962)
    normal=accessor(verts,"VEC3",target=34962)
    idx=accessor(indices,"SCALAR","H",target=34963)
    for color in PALETTE:
        g["materials"].append({"pbrMetallicRoughness":{"baseColorFactor":color,"metallicFactor":0,
                                                       "roughnessFactor":.68},"doubleSided":True})
        g["meshes"].append({"primitives":[{"attributes":{"POSITION":pos,"NORMAL":normal},"indices":idx,
                                                    "material":len(g["materials"])-1}]})
    times=accessor([i/quality["fps"] for i in range(len(frames))],"SCALAR",bounds=True)
    anim=g["animations"][0]
    for i,(name,material) in enumerate(names):
        first=frames[0][i]
        g["nodes"].append({"name":name,"mesh":material,"translation":first[0],"rotation":first[1],"scale":first[2]})
        for j,(path,typ) in enumerate((("translation","VEC3"),("rotation","VEC4"),("scale","VEC3"))):
            values=[row[i][j] for row in frames]
            if path=="rotation":
                for n in range(1,len(values)):
                    if sum(a*b for a,b in zip(values[n-1],values[n]))<0:values[n]=tuple(-x for x in values[n])
            sampler={"input":times,"output":accessor(values,typ),"interpolation":"STEP" if path=="scale" else "LINEAR"}
            anim["channels"].append({"sampler":len(anim["samplers"]),"target":{"node":i,"path":path}})
            anim["samplers"].append(sampler)
    while len(buf)%4:buf.append(0)
    g["buffers"]=[{"byteLength":len(buf)}]
    payload=json.dumps(g,separators=(",",":")).encode()
    payload+=b" "*((-len(payload))%4)
    total=12+8+len(payload)+8+len(buf)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as f:
        f.write(struct.pack("<4sII",b"glTF",2,total))
        f.write(struct.pack("<I4s",len(payload),b"JSON"));f.write(payload)
        f.write(struct.pack("<I4s",len(buf),b"BIN\0"));f.write(buf)
    return {"output":str(output),"frames":len(frames),"nodes":len(names),"mode":"animated procedural 3D GLB"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("motion");p.add_argument("video");p.add_argument("output")
    a=p.parse_args()
    print(json.dumps(export(a.motion,a.video,a.output),indent=2))
