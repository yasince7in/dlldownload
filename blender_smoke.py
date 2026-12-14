"""Run: blender -b -t 2 --python-exit-code 1 --python blender_smoke.py"""
import sys
import tempfile
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from animation_blender import animate

def main():
    bpy.ops.wm.read_factory_settings(use_empty=False)
    scene = bpy.context.scene
    cube = bpy.data.objects["Cube"]
    cube.name = "SmokeActor"
    end = animate({"fps": 24, "tracks": [{"object": cube.name, "keys": [
        {"time": 0, "position": [0, 0, 0]},
        {"time": 1, "position": [1, 0, 0]}
    ]}]}, bpy)
    assert end == 25 and scene.frame_end == 25
    scene.frame_set(25)
    assert abs(cube.location.x - 1) < 0.0001
    scene.frame_set(1)
    assert abs(cube.location.x) < 0.0001
    cube.animation_data_clear()
    end = animate({"fps": 24, "locomotion_tracks": [{
        "object": cube.name, "waypoints": [[0,0,0],[0,2,0],[2,2,0]], "speed": 2
    }]}, bpy)
    assert end == 61
    scene.frame_set(13)
    assert abs(cube.location.y - 1) < 0.0001
    scene.frame_set(31)
    assert abs(cube.location.y - 2) < 0.0001
    assert abs(cube.location.x) < 0.0001
    scene.frame_set(61)
    assert abs(cube.location.x - 2) < 0.0001
    scene.frame_set(1)
    # Real evaluated armature and IK constraint smoke test.
    from animation_terrain import sample_bone, ground_at
    from animation_foot_ik import apply_foot_ik
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0,0,-2))
    ground=bpy.context.object
    hit=ground_at(scene,bpy.context.evaluated_depsgraph_get(),5,5)
    assert hit["object"]==ground.name and abs(hit["position"][2]+2)<1e-5
    bpy.ops.object.armature_add(location=(5,5,0))
    rig=bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    upper=rig.data.edit_bones[0]
    upper.name="Upper"
    upper.head=(0,0,0)
    upper.tail=(0,0.3,-1)
    lower=rig.data.edit_bones.new("Lower")
    lower.head=upper.tail
    lower.tail=(0,0,-2)
    lower.parent=upper
    lower.use_connect=True
    bpy.ops.object.mode_set(mode="OBJECT")
    points=sample_bone(bpy,rig.name,"Lower",1,3)
    assert len(points)==3 and abs(points[0][2]+2)<1e-5
    apply_foot_ik(bpy,[{"rig":rig.name,"bone":"Lower","contacts":[
        {"start":0,"end":0.5,"position":[5,5.2,-1.8]}]}],24)
    scene.frame_set(6)
    points=sample_bone(bpy,rig.name,"Lower",6,6)
    assert sum((a-b)**2 for a,b in zip(points[0],[5,5.2,-1.8]))<0.0025
    scene.frame_set(1)
    # Verify local rotational transfer on differently oriented rest bones.
    from animation_retarget import retarget_pose
    from mathutils import Quaternion
    import math
    actors=[]
    for name,tail in [("RetargetSource",(0,0,1)),("RetargetTarget",(0,1,0))]:
        bpy.ops.object.armature_add(location=(8,8,0))
        actor=bpy.context.object
        actor.name=name
        bpy.ops.object.mode_set(mode="EDIT")
        bone=actor.data.edit_bones[0]
        bone.name="Head"
        bone.head=(0,0,0)
        bone.tail=tail
        bpy.ops.object.mode_set(mode="OBJECT")
        actors.append(actor)
    src,dst=actors
    src.pose.bones["Head"].rotation_mode="QUATERNION"
    src.pose.bones["Head"].rotation_quaternion=Quaternion((1,0,0),0.4)
    bpy.context.view_layer.update()
    assert retarget_pose(bpy,src.name,dst.name)==["head"]
    bpy.context.view_layer.update()
    def rest_delta(actor):
        bone=actor.pose.bones["Head"]
        rest=bone.bone.matrix_local.to_quaternion()
        return rest @ bone.matrix_basis.to_quaternion() @ rest.inverted()
    assert abs(rest_delta(src).dot(rest_delta(dst)))>0.9999
    from animation_bake import bake
    source_bone=src.pose.bones["Head"]
    for frame,angle in [(1,0.0),(5,0.4),(9,0.8)]:
        source_bone.rotation_quaternion=Quaternion((1,0,0),angle)
        source_bone.keyframe_insert(data_path="rotation_quaternion",frame=frame)
    baked=bake(bpy,src.name,dst.name,"SmokeRetarget",1,9)
    assert baked.use_fake_user
    for frame in (1,5,9):
        scene.frame_set(frame)
        assert abs(rest_delta(src).dot(rest_delta(dst)))>0.9999
    scene.frame_set(1)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 2
    scene.render.resolution_x = 128
    scene.render.resolution_y = 128
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "smoke.png"
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        assert target.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        blend = Path(folder) / "smoke.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        assert blend.stat().st_size > 0
    print("NOVA_BLENDER_SMOKE_OK")

if __name__ == "__main__":
    main()
