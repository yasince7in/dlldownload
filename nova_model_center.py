import argparse,json,hashlib,shutil,os,importlib.util
from pathlib import Path
from urllib.request import urlopen
from nova_wan_setup import FILES,setup

def inventory(comfy_root,home=None,opener=urlopen,verify=False):
    root=Path(comfy_root).resolve()
    home=Path(home or Path.home()/"NovaVideos")
    lock=root/"nova-wan-model-lock.json"
    assets={}
    if lock.is_file():
        assets={a["path"]:a for a in json.loads(lock.read_text(encoding="utf-8"))["assets"]}
    wan=[]
    for name in sorted(FILES):
        key="models/"+name
        p=root/key
        asset=assets.get(key)
        state="missing"
        if p.is_file():
            state="unverified"
            if asset:
                state="size_ok" if p.stat().st_size==asset["size"] else "size_mismatch"
                if verify and state=="size_ok":
                    with p.open("rb") as f: digest=hashlib.file_digest(f,"sha256").hexdigest()
                    state="verified" if digest==asset["sha256"] else "hash_mismatch"
        wan.append({"path":key,"status":state,"bytes":p.stat().st_size if p.is_file() else 0})
    ollama=[]
    error=None
    try:
        with opener("http://127.0.0.1:11434/api/tags",timeout=5) as response:
            ollama=[m["name"] for m in json.load(response)["models"]]
    except (OSError,ValueError,KeyError) as exc:error=str(exc)
    parent=root
    while not parent.exists():parent=parent.parent
    landmark=os.environ.get("NOVA_FACE_LANDMARK_MODEL")
    dependencies={name:importlib.util.find_spec(name) is not None for name in ("mediapipe","cv2","faster_whisper")}
    return {"face_landmark_present":bool(landmark and Path(landmark).is_file()),"local_dependencies":dependencies,"wan":wan,"disk_free_bytes":shutil.disk_usage(parent).free,"ollama_models":ollama,"ollama_error":error,"piper_executable":shutil.which("piper"),"voice_profiles":sorted(p.stem for p in (home/"voices").glob("*.json")),"lipsync_config_present":(home/"lipsync.json").is_file(),"ffmpeg":bool(shutil.which("ffmpeg"))}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("comfy_root",type=Path)
    p.add_argument("--verify",action="store_true")
    p.add_argument("--install-wan",action="store_true")
    p.add_argument("--resume-downloads",action="store_true")
    a=p.parse_args()
    if a.install_wan:setup(a.comfy_root,resumable=a.resume_downloads)
    print(json.dumps(inventory(a.comfy_root,verify=a.verify),ensure_ascii=False,indent=2))
