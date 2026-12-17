"""Conservative offline pose gap repair. Original motion stays untouched.

Only interpolate bounded gaps between two measured points. Do not extrapolate
off-camera joints or label estimated points as measurements.
"""
import argparse
import copy
import json
import math
from pathlib import Path
from nova_pose_preview import visible_pose, report


def repair(data, max_gap_seconds=.25, max_jump=.25):
    if not math.isfinite(max_gap_seconds) or not 0 < max_gap_seconds <= .5:
        raise ValueError("Gap must be between zero and 0.5 seconds")
    if not math.isfinite(max_jump) or not 0 < max_jump <= .5:
        raise ValueError("Invalid allowed displacement")
    measured = report(data)
    result = copy.deepcopy(data)
    frames = result["frames"]
    limit = min(15, int(measured["fps"] * max_gap_seconds))
    observed = [visible_pose(f) for f in data["frames"]]
    if data.get("motion_repair"):
        raise ValueError("Use original measured motion.json")
    inferred = [set() for _ in frames]
    def endpoint(i, joint):
        p = data["frames"][i]["pose"][0][joint]
        if len(p) < 3 or not all(math.isfinite(v) for v in p[:3]):
            return None
        return p[:3]
    for joint in range(33):
        previous = None
        for i, valid in enumerate(observed):
            if joint not in valid:
                continue
            if previous is not None and 0 < i-previous-1 <= limit:
                a, b = endpoint(previous, joint), endpoint(i, joint)
                if a is not None and b is not None and math.dist(a[:2], b[:2]) <= max_jump:
                    for k in range(previous+1, i):
                        f = frames[k]
                        # Do not invent a full pose in wholly untracked frames.
                        if not f.get("pose") or not f.get("pose_visibility"):
                            continue
                        p, vis = f["pose"][0], f["pose_visibility"][0]
                        pres = f.get("pose_presence")
                        if joint >= len(p) or joint >= len(vis):
                            continue
                        if pres and joint >= len(pres[0]):
                            continue
                        # A joint explicitly outside the image remains unavailable.
                        old = data["frames"][k]["pose"][0][joint]
                        if len(old) >= 2 and all(math.isfinite(x) for x in old[:2]) and not all(0 <= x <= 1 for x in old[:2]):
                            continue
                        t = (k-previous)/(i-previous)
                        p[joint] = [(1-t)*x+t*y for x,y in zip(a,b)]
                        vis[joint] = .51
                        if pres:
                            pres[0][joint] = .51
                        inferred[k].add(joint)
            previous = i
    for i, f in enumerate(frames):
        f["inferred_pose_joints"] = sorted(inferred[i])
    result["motion_repair"] = {
        "method": "bounded_linear_interpolation",
        "max_gap_seconds": max_gap_seconds,
        "max_gap_frames": limit,
        "measured_quality": measured,
        "inferred_joint_samples": sum(map(len,inferred)),
        "frames_with_inference": sum(bool(x) for x in inferred),
        "render_quality_including_estimates": report(result),
        "warning": "Interpolated joints are estimates, never measured motion. Long and out-of-frame gaps are not reconstructed."
    }
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("motion", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--max-gap-seconds", type=float, default=.25)
    a = p.parse_args()
    if a.output.resolve() == a.motion.resolve() or a.output.exists():
        raise FileExistsError(a.output)
    repaired = repair(json.loads(a.motion.read_text()), a.max_gap_seconds)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("x") as f:
        json.dump(repaired, f, separators=(",",":"), allow_nan=False)
    print(json.dumps(repaired["motion_repair"], indent=2))


if __name__ == "__main__":
    main()
