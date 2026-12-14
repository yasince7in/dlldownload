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
