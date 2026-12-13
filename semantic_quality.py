"""Run a trusted local evaluator; scores require independently calibrated models."""
import json
import math
import subprocess
from pathlib import Path

def evaluate_semantics(video, reference, audio, engine, thresholds):
    paths = [Path(p).resolve(strict=True) for p in (video, reference, audio, engine)]
    if not all(p.is_file() for p in paths):
        raise ValueError("Expected local files")
    keys = ("identity", "lip_sync", "voice")
    def valid(x):
        return type(x) in (int, float) and math.isfinite(x) and 0 <= x <= 1
    if any(not valid(thresholds.get(k)) or thresholds[k] <= 0 for k in keys):
        raise ValueError("Explicit calibrated thresholds required")
    v, r, a, e = paths
    result = subprocess.run([str(e), "--video", str(v), "--reference", str(r), "--audio", str(a)], capture_output=True, check=True, timeout=600)
    scores = json.loads(result.stdout)
    if not isinstance(scores, dict) or any(not valid(scores.get(k)) for k in keys):
        raise ValueError("Invalid evaluator scores")
    return {"identity_verified": scores["identity"] >= thresholds["identity"],
            "lip_sync_verified": scores["lip_sync"] >= thresholds["lip_sync"],
            "voice_verified": scores["voice"] >= thresholds["voice"],
            "scores": {k: scores[k] for k in keys}}
