import array,json,math,subprocess,sys

def inspect(video,ffmpeg="ffmpeg",ffprobe="ffprobe"):
    info=json.loads(subprocess.check_output([ffprobe,"-v","error","-show_streams","-show_format","-of","json",str(video)],timeout=30))
    streams=info["streams"]
    audio=next((s for s in streams if s["codec_type"]=="audio"),None)
    seconds=float(info["format"]["duration"])
    if not 0<seconds<=60:raise ValueError("Unsupported clip duration")
    if audio is None:return {"has_audio":False,"duration":seconds}
    raw=subprocess.check_output([ffmpeg,"-nostdin","-v","error","-i",str(video),"-map","0:a:0","-ac","1","-ar","16000","-f","s16le","-"],timeout=90)
    samples=array.array("h");samples.frombytes(raw)
    if sys.byteorder!="little":samples.byteswap()
    if not samples:return {"has_audio":False,"duration":seconds}
    peak=max(abs(x) for x in samples)/32768
    rms=math.sqrt(sum(x*x for x in samples)/len(samples))/32768
    blocks=[samples[i:i+1600] for i in range(0,len(samples),1600)]
    silent=[math.sqrt(sum(x*x for x in b)/len(b))/32768<0.0032 for b in blocks]
    return {"has_audio":True,"duration":seconds,"audio_seconds":len(samples)/16000,"peak_dbfs":20*math.log10(max(peak,1e-9)),"rms_dbfs":20*math.log10(max(rms,1e-9)),"near_clip_ratio":sum(abs(x)>=32700 for x in samples)/len(samples),"silent_fraction":sum(silent)/len(silent)}

def warnings(metrics,scene):
    if not scene.get("dialogue"):return []
    if not metrics["has_audio"]:return ["Dialogue expected but audio is missing"]
    issues=[]
    if metrics["silent_fraction"]>.95:issues.append("Dialogue track is almost entirely silent")
    if metrics["near_clip_ratio"]>.01:issues.append("Possible audio clipping")
    if abs(metrics["duration"]-metrics["audio_seconds"])>.3:issues.append("Audio and video duration mismatch")
    return issues
