"""Persistent, GPU-gated Nova motion-to-portrait comparison workflow."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from nova_bootstrap import has_gpu

VERSION = "motion-ab-v1"
ROOT = Path(__file__).resolve().parent


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(*cmd):
    subprocess.run([str(x) for x in cmd], check=True,
                   env={**os.environ, "MPLBACKEND": "Agg"})


def atomic_json(path, obj):
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                     dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(obj, f, indent=2, ensure_ascii=False)
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def video_info(path):
    if not Path(path).is_file():
        return None
    p = subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
                        "-show_entries","stream=width,height,duration",
                        "-of","json",str(path)], capture_output=True,text=True)
    if p.returncode:
        return None
    try:
        stream = json.loads(p.stdout)["streams"][0]
        if int(stream["width"]) > 0 and int(stream["height"]) > 0:
            return stream
    except (ValueError, KeyError, IndexError, TypeError):
        pass
    return None


def quality(data):
    s = data["summary"]
    frames = int(s["frames"])
    if frames <= 0 or len(data["frames"]) != frames:
        raise ValueError("Invalid motion data")
    rates = {k: round(100 * int(s[k+"_detected_frames"]) / frames, 2)
             for k in ("face", "pose", "hands")}
    warnings = []
    if s["fps"] < 20:
        warnings.append("Low source FPS: use a brighter recording at 25-30 FPS.")
    if rates["face"] < 95:
        warnings.append("Face tracking gaps may cause instability.")
    if rates["hands"] < 70:
        warnings.append("Hand coverage is low; only portrait transfer is evaluated here.")
    return {"frames":frames,"fps":s["fps"],"coverage_percent":rates,"warnings":warnings}


def make_comparison(left, right, output):
    # Silent, fixed-height comparison. Original/stabilized renders remain untouched.
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        tmp = Path(folder)/"comparison.mp4"
        run("ffmpeg","-nostdin","-v","error","-y","-i",left,"-i",right,
            "-filter_complex",
            "[0:v]scale=-2:480,setsar=1,fps=25[a];[1:v]scale=-2:480,setsar=1,fps=25[b];[a][b]hstack=inputs=2:shortest=1",
            "-an","-c:v","libx264","-pix_fmt","yuv420p", "-movflags","+faststart",tmp)
        if not video_info(tmp):
            raise RuntimeError("Comparison output invalid")
        os.replace(tmp,output)


def workflow(video, drive, runtime, character=None, prepare_only=False):
    video, drive, runtime = map(lambda x: Path(x).resolve(), (video, drive, runtime))
    character = Path(character).resolve() if character else None
    if not video.is_file() or (character and not character.is_file()):
        raise FileNotFoundError("Select existing driving video and character image.")
    if not drive.is_dir():
        raise FileNotFoundError("Mount Google Drive and prepare NovaStudio first.")
    source_hash = digest(video)
    job = drive/"projects"/(VERSION+"-"+source_hash[:20])
    job.mkdir(parents=True,exist_ok=True)
    report_path = job/"status.json"
    report = {"version":VERSION,"video":str(video),"source_sha256":source_hash,
              "job":str(job),"status":"preparing"}
    atomic_json(report_path,report)
    try:
        gpu = has_gpu()
        render = bool(gpu and character and not prepare_only)
        args = [sys.executable,ROOT/"nova_bootstrap.py","--drive",drive,
                "--runtime",runtime,"--motion"]
        if not render:
            args.append("--prepare-only")
        run(*args)
        python = runtime/"nova-motion-env/bin/python"
        motion = job/"motion.json"
        if not motion.exists():
            with tempfile.TemporaryDirectory(dir=job) as folder:
                tmp = Path(folder)/"motion.json"
                run(python,ROOT/"nova_motion_probe.py",video,
                    "--models",drive/"models/motion","--output",tmp)
                quality(json.loads(tmp.read_text(encoding="utf-8")))
                os.replace(tmp,motion)
        data = json.loads(motion.read_text(encoding="utf-8"))
        report["quality"] = quality(data)
        stabilized = job/"stabilized_driver.mp4"
        if not stabilized.exists():
            run(python,ROOT/"nova_motion_stabilizer.py",video,motion,stabilized)
        if not video_info(stabilized):
            raise RuntimeError("Stabilized driving video invalid")
        report.update({"motion":str(motion),"stabilized":str(stabilized),"gpu_detected":gpu})
        if not render:
            report["status"] = "prepared" if prepare_only else (
                "waiting_for_gpu" if not gpu else "waiting_for_character")
        else:
            from nova_portrait_adapter import animate
            renderdir = job/("character-"+digest(character)[:20])
            renderdir.mkdir(exist_ok=True)
            original = renderdir/"original_motion.mp4"
            corrected = renderdir/"stabilized_motion.mp4"
            for source,target in ((video,original),(stabilized,corrected)):
                if not target.exists():
                    animate(character,source,target,root=runtime/"LivePortrait",
                            python=str(runtime/"nova-portrait-env/bin/python"))
                if not video_info(target):
                    raise RuntimeError("Invalid portrait render: "+str(target))
            comparison = renderdir/"comparison.mp4"
            if not comparison.exists():
                make_comparison(original,corrected,comparison)
            if not video_info(comparison):
                raise RuntimeError("Invalid comparison")
            report.update({"status":"comparison_ready","character":str(character),
                           "original_animation":str(original),"stabilized_animation":str(corrected),
                           "comparison":str(comparison),"comparison_audio":False})
        atomic_json(report_path,report)
        return report
    except Exception as e:
        report.update({"status":"failed","error":str(e)})
        atomic_json(report_path,report)
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--video",required=True,type=Path)
    p.add_argument("--character",type=Path)
    p.add_argument("--drive",default="/content/drive/MyDrive/NovaStudio",type=Path)
    p.add_argument("--runtime",default="/content",type=Path)
    p.add_argument("--prepare-only",action="store_true")
    a=p.parse_args()
    print(json.dumps(workflow(a.video,a.drive,a.runtime,a.character,a.prepare_only),indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
