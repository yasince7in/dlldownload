"""Nova Studio Colab bootstrap. Persistent assets in Drive, disposable runtimes in /content."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import zipfile

HF_REPO = "KwaiVGI/LivePortrait"
WEIGHTS = (
    "liveportrait/base_models/appearance_feature_extractor.pth",
    "liveportrait/base_models/motion_extractor.pth",
    "liveportrait/base_models/spade_generator.pth",
    "liveportrait/base_models/warping_module.pth",
    "liveportrait/landmark.onnx",
    "liveportrait/retargeting_models/stitching_retargeting_module.pth",
    "insightface/models/buffalo_l/2d106det.onnx",
    "insightface/models/buffalo_l/det_10g.onnx",
)
MOTION = {
    "face_landmarker.task": "face_landmarker/face_landmarker",
    "pose_landmarker_full.task": "pose_landmarker/pose_landmarker_full",
    "hand_landmarker.task": "hand_landmarker/hand_landmarker",
}
FOLDERS = ("models/liveportrait", "models/motion", "characters", "driving",
           "outputs", "projects", "cache", "logs")


def run(*args, cwd=None):
    subprocess.run([str(a) for a in args], cwd=cwd, check=True,
                   env={**os.environ, "MPLBACKEND": "Agg"})


def has_gpu():
    if not shutil.which("nvidia-smi"):
        return False
    result = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True)
    return result.returncode == 0 and "GPU " in result.stdout


def weight_ok(path):
    if not path.is_file() or path.stat().st_size < 1024:
        return False
    with path.open("rb") as stream:
        return not stream.read(128).startswith(b"version https://git-lfs")


def task_ok(path):
    if not path.is_file():
        return False
    try:
        with zipfile.ZipFile(path) as archive:
            return bool(archive.namelist()) and archive.testzip() is None
    except (OSError, zipfile.BadZipFile):
        return False


def status(drive):
    portrait = drive / "models/liveportrait"
    motion = drive / "models/motion"
    return {
        "gpu_detected": has_gpu(),
        "portrait_missing": [name for name in WEIGHTS if not weight_ok(portrait / name)],
        "motion_missing": [name for name in MOTION if not task_ok(motion / name)],
        "drive_free_gib": round(shutil.disk_usage(drive).free / 2**30, 2),
        "drive": str(drive),
    }


def prepare_models(drive):
    missing = status(drive)
    portrait = drive / "models/liveportrait"
    if missing["portrait_missing"]:
        if shutil.disk_usage(drive).free < 2 * 2**30:
            raise RuntimeError("Drive needs at least 2 GiB free for model preparation.")
        try:
            from huggingface_hub import hf_hub_download
        except ImportError:
            run(sys.executable, "-m", "pip", "install", "huggingface_hub")
            from huggingface_hub import hf_hub_download
        for name in missing["portrait_missing"]:
            target = portrait / name
            hf_hub_download(repo_id=HF_REPO, filename=name, local_dir=portrait,
                            force_download=target.exists())
            if not weight_ok(target):
                raise RuntimeError("Invalid model: " + name)
    for name in missing["motion_missing"]:
        target = drive / "models/motion" / name
        part = target.with_suffix(".task.part")
        url = "https://storage.googleapis.com/mediapipe-models/" + MOTION[name] + "/float16/1/" + name
        try:
            with urllib.request.urlopen(url, timeout=120) as response, part.open("wb") as out:
                shutil.copyfileobj(response, out)
            if not task_ok(part):
                raise RuntimeError("Invalid MediaPipe bundle: " + name)
            os.replace(part, target)
        finally:
            part.unlink(missing_ok=True)
    result = status(drive)
    if result["portrait_missing"] or result["motion_missing"]:
        raise RuntimeError("Model preparation incomplete: " + json.dumps(result))
    print("Persistent models ready.", flush=True)


def link_weights(source, target):
    if target.is_symlink():
        if target.resolve() != source.resolve():
            raise RuntimeError("Existing weights link points elsewhere: " + str(target))
        return
    target.mkdir(exist_ok=True)
    # Preserve existing weights, only link the required files that are not valid.
    for name in WEIGHTS:
        dest = target / name
        if weight_ok(dest):
            continue
        if dest.exists() or dest.is_symlink():
            raise RuntimeError("Invalid existing weight; inspect manually: " + str(dest))
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.symlink_to(source / name)


def prepare_motion(runtime):
    env = runtime / "nova-motion-env"
    python = env / "bin/python"
    if not python.exists():
        run(sys.executable, "-m", "venv", "--without-pip", env)
    try:
        run(python, "-c", "import cv2, mediapipe; from mediapipe.tasks.python import vision")
    except subprocess.CalledProcessError:
        run(sys.executable, "-m", "pip", "--python", python, "install", "pip")
        run(python, "-m", "pip", "install", "mediapipe==0.10.35", "opencv-python-headless")
        run(python, "-m", "pip", "check")
        run(python, "-c", "import cv2, mediapipe; from mediapipe.tasks.python import vision")
    print("Motion environment import test passed.", flush=True)


def prepare_portrait(drive, runtime):
    root = runtime / "LivePortrait"
    env = runtime / "nova-portrait-env"
    python = env / "bin/python"
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg and ffprobe are required.")
    if not root.exists():
        run("git", "clone", "--depth", "1", "https://github.com/KwaiVGI/LivePortrait.git", root)
    if not (root / "inference.py").is_file():
        raise RuntimeError("LivePortrait checkout incomplete: " + str(root))
    link_weights(drive / "models/liveportrait", root / "pretrained_weights")
    if not python.exists():
        if not shutil.which("uv"):
            run(sys.executable, "-m", "pip", "install", "uv")
        run("uv", "python", "install", "3.10")
        run("uv", "venv", "--python", "3.10", "--seed", env)
    smoke = ("import torch, cv2, onnxruntime; "
             "assert torch.cuda.is_available(), 'CUDA unavailable'; "
             "assert (torch.ones((2,2), device='cuda') @ torch.ones((2,2), device='cuda'))[0,0].item() == 2; "
             "print(torch.cuda.get_device_name(0))")
    marker = env / ".nova-portrait-ready"
    if not marker.exists():
        run(python, "-m", "pip", "install", "torch==2.3.1", "torchvision==0.18.1",
            "--index-url", "https://download.pytorch.org/whl/cu118")
        run(python, "-m", "pip", "install", "-r", root / "requirements.txt", cwd=root)
        run(python, "-m", "pip", "check")
        run(python, "-c", smoke)
        run(python, root / "inference.py", "--help", cwd=root)
        marker.touch()
    else:
        run(python, "-c", smoke)
        run(python, root / "inference.py", "--help", cwd=root)
    print("Portrait CUDA and entrypoint checks passed; actual rendering still needs a test.", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drive", type=Path, default=Path("/content/drive/MyDrive/NovaStudio"))
    parser.add_argument("--runtime", type=Path, default=Path("/content"))
    parser.add_argument("--status", action="store_true", help="Read-only model/GPU check")
    parser.add_argument("--prepare-only", action="store_true", help="Prepare persistent models, skip GPU environment")
    parser.add_argument("--motion", action="store_true", help="Also install CPU motion analysis environment")
    args = parser.parse_args(argv)
    drive, runtime = args.drive.resolve(), args.runtime.resolve()
    # Do not create a fake Drive tree when the default mount is missing.
    if not drive.parent.is_dir():
        parser.error("Mount Google Drive first or supply an existing parent with --drive.")
    if args.status:
        if not drive.is_dir():
            parser.error("NovaStudio directory does not exist.")
        print(json.dumps(status(drive), indent=2))
        return 0
    for folder in FOLDERS:
        (drive / folder).mkdir(parents=True, exist_ok=True)
    print(json.dumps(status(drive), indent=2), flush=True)
    prepare_models(drive)
    if args.motion:
        prepare_motion(runtime)
    if not args.prepare_only and has_gpu():
        prepare_portrait(drive, runtime)
    else:
        print("GPU setup skipped: no GPU detected or prepare-only selected.", flush=True)
    print(json.dumps(status(drive), indent=2), flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print("Nova bootstrap failed:", error, file=sys.stderr)
        sys.exit(1)

