"""Apply physically based material presets to existing Blender materials."""
import math
PRESETS={
    "plastic":(0.0,0.32,0.0,1.46),
    "metal":(1.0,0.24,0.0,1.45),
    "glass":(0.0,0.06,1.0,1.45),
    "wood":(0.0,0.48,0.0,1.45),
    "fabric":(0.0,0.78,0.0,1.46),
    "skin":(0.0,0.42,0.0,1.4),
}
def apply_materials(bpy,specs):
    planned=[]
    for spec in specs:
        material=bpy.data.materials.get(spec["material"])
        if material is None: raise ValueError("Unknown material")
        preset=spec["preset"]
        if preset not in PRESETS: raise ValueError("Unknown preset")
        color=spec.get("color")
        if color is not None and (not isinstance(color,list) or len(color)!=3 or any(type(x) not in (int,float) or not math.isfinite(x) or not 0<=x<=1 for x in color)):
            raise ValueError("Expected linear RGB color")
        planned.append((material,preset,color))
    for material,preset,color in planned:
        material.use_nodes=True
        nodes=material.node_tree.nodes
        shader=next((n for n in nodes if n.type=="BSDF_PRINCIPLED"),None)
        if shader is None: raise ValueError("Material needs a Principled BSDF shader")
        metal,rough,transmission,ior=PRESETS[preset]
        values={"Metallic":metal,"Roughness":rough,"Transmission Weight":transmission,"IOR":ior,"Subsurface Weight":0.08 if preset=="skin" else 0.0}
        if color is not None: values["Base Color"]=(*color,1.0)
        for key,value in values.items():
            socket=shader.inputs[key]
            if not socket.is_linked: socket.default_value=value
    return len(planned)
