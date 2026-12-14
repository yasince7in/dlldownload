import subprocess
import statistics
from nova_spoken_film import duration

def inspect(video,ffmpeg="ffmpeg",ffprobe="ffprobe"):
    seconds=duration(video,ffprobe)
    if not 0<seconds<=60:raise ValueError("Unsupported clip duration")
    width,height=96,64
    size=width*height
    raw=subprocess.check_output([ffmpeg,"-nostdin","-v","error","-i",str(video),"-an","-vf","fps=12,scale=96:64,format=gray","-f","rawvideo","-pix_fmt","gray","-"],timeout=90)
    if len(raw)%size or len(raw)<size*2:raise ValueError("Insufficient decoded frames")
    frames=[raw[i:i+size] for i in range(0,len(raw),size)]
    brightness=[sum(f)/size for f in frames]
    differences=[sum(abs(x-y) for x,y in zip(a,b))/size for a,b in zip(frames,frames[1:])]
    longest=run=0
    for d in differences:
        run=run+1 if d<0.35 else 0
        longest=max(longest,run)
    jumps=[i+1 for i,d in enumerate(differences) if d>max(35,statistics.median(differences)*5)]
    flicker=sum(1 for a,b,c in zip(brightness,brightness[1:],brightness[2:]) if abs(b-a)>12 and abs(c-b)>12 and (b-a)*(c-b)<0)
    return {"sample_fps":12,"frames":len(frames),"freeze_seconds":longest/12,"abrupt_changes_seconds":[round(i/12,3) for i in jumps],"brightness_reversals":flicker,"median_frame_difference":statistics.median(differences)}

def warnings(metrics,scene):
    issues=[]
    if metrics["freeze_seconds"]>=1 and scene.get("expect_motion") is True:
        issues.append("Expected motion but detected a near-static interval")
    if metrics["abrupt_changes_seconds"] and scene.get("continuous_shot") is True:
        issues.append("Unexpected abrupt frame changes in continuous shot")
    if metrics["brightness_reversals"]>=3 and not scene.get("intentional_flashing",False):
        issues.append("Repeated abrupt brightness reversals; possible flicker")
    return issues
