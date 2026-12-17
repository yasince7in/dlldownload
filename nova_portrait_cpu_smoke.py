"""Experimental CPU-only LivePortrait smoke render; separate from GPU environment."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from nova_bootstrap import link_weights, WEIGHTS, weight_ok
from nova_motion_workflow import video_info


def call(*args, cwd=None, timeout=None, capture=False):
    cmd = [str(a) for a in args]
    env = {**os.environ, "MPLBACKEND":"Agg", "CUDA_VISIBLE_DEVICES":"",
           "OMP_NUM_THREADS":"2", "MKL_NUM_THREADS":"2"}
    result = subprocess.run(cmd, cwd=cwd, env=env, check=True, timeout=timeout,
                            text=True, stdout=subprocess.PIPE if capture else None,
                            stderr=subprocess.STDOUT if capture else None)
    return result.stdout if capture else None


def cpu_flags(help_text):
    flags = ["--flag-force-cpu", "--no-flag-use-half-precision"]
    for flag in flags:
        if flag not in help_text:
            raise RuntimeError("LivePortrait CPU option unavailable: "+flag)
    return flags


def setup(drive, runtime):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("FFmpeg and ffprobe are required")
    if shutil.disk_usage(runtime).free < 5*2**30:
        raise RuntimeError("At least 5 GiB of temporary runtime storage is required")
    weights = drive/"models/liveportrait"
    if not all(weight_ok(weights / name) for name in WEIGHTS):
        raise RuntimeError("Persistent portrait weights missing. Run nova_bootstrap.py --prepare-only.")
    root = runtime/"LivePortrait"
    if not root.exists():
        call("git","clone","--depth","1","https://github.com/KwaiVGI/LivePortrait.git",root)
    if not (root/"inference.py").is_file():
        raise RuntimeError("Incomplete LivePortrait checkout")
    link_weights(weights,root/"pretrained_weights")
    env = runtime/"nova-portrait-cpu-env"
    py = env/"bin/python"
    if not py.exists():
        if not shutil.which("uv"):
            call(sys.executable,"-m","pip","install","uv")
        call("uv","python","install","3.10")
        call("uv","venv","--python","3.10","--seed",env)
    stamp=env/".nova-cpu-ready-v1"
    if not stamp.exists():
        call(py,"-m","pip","install","torch==2.3.1","torchvision==0.18.1",
             "--index-url","https://download.pytorch.org/whl/cpu")
        call(py,"-m","pip","install","-r",root/"requirements_base.txt",
             "onnxruntime==1.18.0","transformers==4.38.0",cwd=root)
        call(py,"-m","pip","check")
    call(py,"-c","import torch, cv2, onnxruntime; assert torch.version.cuda is None; assert 'CPUExecutionProvider' in onnxruntime.get_available_providers(); print(torch.__version__)")
    help_text=call(py,root/"inference.py","--help",cwd=root,capture=True,timeout=120)
    flags=cpu_flags(help_text)
    stamp.touch()
    return root,py,flags


def smoke(character,video,output,drive,runtime):
    character,video,output,drive,runtime=map(lambda p:Path(p).resolve(),
                                             (character,video,output,drive,runtime))
    if not character.is_file() or not video.is_file():
        raise FileNotFoundError("Character or driver does not exist")
    if output.exists():
        raise FileExistsError("Choose a different CPU test output path")
    output.parent.mkdir(parents=True,exist_ok=True)
    root,py,flags=setup(drive,runtime)
    with tempfile.TemporaryDirectory(prefix="nova-cpu-",dir=runtime) as folder:
        tmp=Path(folder)
        sample=tmp/"driver.mp4"
        call("ffmpeg","-nostdin","-v","error","-y","-i",video,"-t","2",
             "-vf","fps=6,scale=512:512:force_original_aspect_ratio=decrease:force_divisible_by=2",
             "-an","-c:v","libx264","-pix_fmt","yuv420p",sample,timeout=120)
        if not video_info(sample):
            raise RuntimeError("Invalid driver sample")
        renders=tmp/"renders"
        renders.mkdir()
        call(py,"-u",root/"inference.py","-s",character,"-d",sample,"-o",renders,
             *flags,cwd=root,timeout=1200)
        candidates=[p for p in renders.glob("*.mp4") if not p.stem.endswith("_concat")]
        if len(candidates)!=1 or not video_info(candidates[0]):
            raise RuntimeError("CPU renderer did not produce one valid animation")
        # Re-encode for playback; temporary output in destination directory.
        with tempfile.TemporaryDirectory(dir=output.parent) as staging:
            target=Path(staging)/"preview.mp4"
            call("ffmpeg","-nostdin","-v","error","-y","-i",candidates[0],
                 "-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",target)
            if not video_info(target):
                raise RuntimeError("Invalid preview")
            if output.exists():
                raise FileExistsError(output)
            os.replace(target,output)
    print("CPU preview:", output, flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--character",required=True)
    p.add_argument("--video",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--drive",default="/content/drive/MyDrive/NovaStudio")
    p.add_argument("--runtime",default="/content")
    a=p.parse_args()
    smoke(a.character,a.video,a.output,a.drive,a.runtime)
