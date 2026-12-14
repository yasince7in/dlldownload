"""Compare timestamped mouth-motion evidence with speech intervals.
This is a motion proxy, not phoneme-level lip sync verification.
"""
import math

def measure(samples, intervals, threshold=0.03):
    if not math.isfinite(threshold) or threshold<=0:
        raise ValueError("Invalid motion threshold")
    if not intervals or len(samples)<2:
        return {"status":"unknown","reason":"Insufficient evidence"}
    for start,end in intervals:
        if not all(math.isfinite(x) for x in (start,end)) or not 0<=start<end:
            raise ValueError("Invalid speech interval")
    inside=[]; outside=[]
    previous=-1
    for t,motion in samples:
        if not math.isfinite(t) or t<=previous or t<0:
            raise ValueError("Invalid sample timestamp")
        previous=t
        if motion is None:
            continue
        if not math.isfinite(motion) or motion<0:
            raise ValueError("Invalid motion sample")
        target=inside if any(a<=t<b for a,b in intervals) else outside
        target.append(motion>=threshold)
    if len(inside)<5 or len(outside)<5:
        return {"status":"unknown","reason":"Insufficient visible speech or silence samples"}
    return {"status":"measured","speech_motion_fraction":sum(inside)/len(inside),
            "silence_motion_fraction":sum(outside)/len(outside),
            "speech_samples":len(inside),"silence_samples":len(outside)}
