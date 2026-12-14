"""Compile and apply facial performance and camera cuts for authored rigs."""
from animation_lipsync import jaw_track
from animation_performance_tracks import plan_performance
from animation_emotion_tracks import plan_emotions
from animation_interaction import plan_camera,apply_cuts
from animation_face import animate_face

def compile_scene(cues,actors,duration,fps=24):
    staging=plan_camera(cues,actors,fps)
    tracks=[]
    seen=set()
    for name,actor in actors.items():
        mesh=actor["mesh"]
        own=[c for c in cues if c["character"]==name]
        generated=[jaw_track(own,name,mesh,actor.get("jaw","JawOpen"),fps)]
        generated.extend(plan_performance(name,mesh,cues,duration,fps,blink=actor.get("blink","Blink"),reaction=actor.get("reaction")))
        emotions=[{"start":c["start"],"end":c["end"],"emotion":c.get("emotion","neutral"),"intensity":c.get("intensity",1)} for c in own]
        generated.extend(plan_emotions(mesh,emotions,actor.get("emotions",{}),duration,fps))
        for track in generated:
            key=(track["object"],track["shape"])
            if key in seen:
                raise ValueError("Conflicting facial channels: "+str(key))
            seen.add(key)
            if track["keys"]: tracks.append(track)
    return {"face_tracks":tracks,**staging}

def apply_scene(bpy,cues,actors,cameras,duration,fps=24):
    plan=compile_scene(cues,actors,duration,fps)
    for shot in plan["shots"]:
        key=shot["target"] if shot["target"] is not None else "wide"
        if key not in cameras or cameras[key].type!="CAMERA":
            raise ValueError("Missing camera: "+str(key))
    end=animate_face(bpy,plan["face_tracks"],fps)
    apply_cuts(bpy.context.scene,cameras,plan["shots"])
    return {"end_frame":end,"shots":plan["shots"],"gaze":plan["gaze"]}
