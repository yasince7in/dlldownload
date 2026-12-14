"""Run inside Blender with --background --python animation_blender.py -- manifest.json."""
import json
import sys
from pathlib import Path

def animate(spec, bpy):
    fps=spec.get("fps",30)
    if type(fps) is not int or not 1<=fps<=60: raise ValueError("Invalid fps")
    scene=bpy.context.scene
    scene.render.fps=fps
    scene.frame_start=1
    end=1
    tracks=list(spec.get("tracks",[]))
    rig_tracks=list(spec.get("rig_tracks",[]))
    if spec.get("locomotion_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_locomotion import plan
        for item in spec["locomotion_tracks"]:
            motion=plan(item["object"],item["waypoints"],item.get("speed",1.4),fps)
            if any(t["object"]==item["object"] for t in tracks):
                raise ValueError("Conflicting object motion tracks")
            if item.get("terrain"):
                from animation_adaptive_motion import adapt_track
                from animation_terrain import ground_at
                terrain=item["terrain"]
                depsgraph=bpy.context.evaluated_depsgraph_get()
                allowed=set(terrain["objects"])
                def query(x,y):
                    hit=ground_at(scene,depsgraph,x,y)
                    return hit if hit and hit["object"] in allowed else None
                motion["track"]=adapt_track(motion["track"],query,
                    clearance=terrain.get("clearance",0),
                    max_slope=terrain.get("max_slope",35),
                    max_step=terrain.get("max_step",0.3),
                    spacing=terrain.get("spacing",0.1))
            motion["track"]["linear"]=True
            tracks.append(motion["track"])
            if item.get("gait"):
                from animation_gait import gait_cycles
                gait=item["gait"]
                cycles=gait_cycles(motion,gait["stride"],gait["cycle_seconds"])
                rig_tracks.append({"rig":item["object"],"clips":[
                    {"action":gait["action"],"start":g["start"],
                     "duration":g["duration"],"repeat":g["cycles"]}
                    for g in cycles]})
    for track in tracks:
        obj=bpy.data.objects.get(track["object"])
        if obj is None: raise ValueError("Unknown object: "+track["object"])
        for key in track["keys"]:
            frame=round(key["time"]*fps)+1
            obj.location=key["position"]
            obj.keyframe_insert(data_path="location",frame=frame)
            if "rotation" in key:
                obj.rotation_mode="XYZ"
                obj.rotation_euler=key["rotation"]
                obj.keyframe_insert(data_path="rotation_euler",frame=frame)
            end=max(end,frame)
        if track.get("linear"):
            action=obj.animation_data.action
            for curve in action.fcurves:
                if curve.data_path in ("location","rotation_euler"):
                    for point in curve.keyframe_points:
                        point.interpolation="LINEAR"
    if spec.get("procedural_actions"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_procedural import generate
        for item in spec["procedural_actions"]:
            generate(bpy,item,fps)
    if spec.get("gesture_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_gesture import plan_gestures
        for item in spec["gesture_tracks"]:
            gesture=plan_gestures(item["rig"],item["dialogue"],item["actions"],item.get("seed",42))
            if gesture["clips"]:
                gesture["layer"]="Gesture"
                gesture["blend"]=item.get("blend","COMBINE")
                if any(t["rig"]==gesture["rig"] and t.get("layer","Motion")=="Gesture" for t in rig_tracks):
                    raise ValueError("Duplicate gesture layer")
                rig_tracks.append(gesture)
    if rig_tracks:
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_rig import schedule
        end=max(end,schedule(rig_tracks,bpy,fps))
    if spec.get("camera"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_camera import configure_camera
        configure_camera(scene,bpy,spec["camera"])
    if spec.get("materials"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_material import apply_materials
        apply_materials(bpy,spec["materials"])
    if spec.get("lighting"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_lighting import apply_lighting
        apply_lighting(bpy,spec["lighting"])
    if spec.get("speech_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_viseme import compile_visemes
        from animation_face import animate_face
        mouth=[]
        for speech in spec["speech_tracks"]:
            mouth.extend(compile_visemes(speech["phonemes"],speech["object"],speech["shapes"],fps))
        end=max(end,animate_face(bpy,mouth,fps))
    if spec.get("idle_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_behavior import idle_tracks
        from animation_face import animate_face
        idle=[]
        for item in spec["idle_tracks"]:
            idle.extend(idle_tracks(item["object"],item["blink"],item["breath"],item["duration"],item.get("seed",42),fps))
        end=max(end,animate_face(bpy,idle,fps))
    if spec.get("emotion_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_emotion import emotion_tracks
        from animation_face import animate_face
        emotions=[]
        for item in spec["emotion_tracks"]:
            emotions.extend(emotion_tracks(item["object"],item["shapes"],item["cues"],fps))
        end=max(end,animate_face(bpy,emotions,fps))
    if spec.get("gaze_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_gaze import apply_gaze
        end=max(end,apply_gaze(bpy,spec["gaze_tracks"],fps))
    if spec.get("face_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_face import animate_face
        end=max(end,animate_face(bpy,spec["face_tracks"],fps))
    if spec.get("physics"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_physics import apply_physics
        apply_physics(scene,bpy,spec["physics"])
    if spec.get("attachment_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_attachment import attach_props
        end=max(end,attach_props(bpy,spec["attachment_tracks"],fps))
    if spec.get("handoff_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_handoff import apply_handoffs
        end=max(end,apply_handoffs(bpy,spec["handoff_tracks"],fps))
    foot_tracks=list(spec.get("foot_ik_tracks",[]))
    if spec.get("auto_foot_tracks"):
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_terrain import sample_bone
        from animation_foot_contact import detect
        for item in spec["auto_foot_tracks"]:
            points=sample_bone(bpy,item["rig"],item["bone"],1,end)
            contacts=detect(points,fps,ground=item.get("ground",0),
                height_tolerance=item.get("height_tolerance",0.04),
                speed_tolerance=item.get("speed_tolerance",0.12))
            foot_tracks.append(dict(item,contacts=contacts))
    if foot_tracks:
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from animation_foot_ik import apply_foot_ik
        end=max(end,apply_foot_ik(bpy,foot_tracks,fps))
    scene.frame_end=end
    scene.frame_set(1)
    return end

def main():
    import bpy
    args=sys.argv[sys.argv.index("--")+1:]
    spec=json.loads(Path(args[0]).read_text(encoding="utf-8"))
    source=Path(spec["source"]).resolve(strict=True)
    output=Path(spec["output"]).resolve()
    if output.exists() or output.suffix!=".blend": raise ValueError("Output must be a new blend file")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    animate(spec,bpy)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))

if __name__=="__main__": main()
