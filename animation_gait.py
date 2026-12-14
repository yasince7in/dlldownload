"""Match in-place gait cycles to ground speed; no foot IK is performed."""
import math

def gait_cycles(motion, stride, cycle_seconds):
    for value in (stride,cycle_seconds):
        if type(value) not in (int,float) or not math.isfinite(value) or value<=0:
            raise ValueError("Invalid gait calibration")
    result=[]
    for segment in motion["segments"]:
        duration=segment["duration"]
        speed=segment["speed"]
        cycles=duration*speed/stride
        result.append({"start":segment["start"],"duration":duration,
                       "cycles":cycles,"playback_rate":speed*cycle_seconds/stride})
    return result
