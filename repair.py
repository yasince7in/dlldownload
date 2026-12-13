"""Retry individual scene candidates; never equate technical checks with identity."""
from pathlib import Path
import tempfile
import shutil
import subprocess
from quality import evaluate

def repair_scene(render, output, semantic_check=None, attempts=3, technical_check=evaluate):
    if type(attempts) is not int or not 1 <= attempts <= 5:
        raise ValueError("Attempts must be between 1 and 5")
    target = Path(output).resolve()
    if target.exists() or target.suffix.lower() != ".mp4":
        raise ValueError("Choose a new MP4 output")
    reports = []
    with tempfile.TemporaryDirectory() as directory:
        for attempt in range(1, attempts + 1):
            candidate = Path(directory) / f"candidate-{attempt}.mp4"
            try:
                render(attempt, candidate)
                report = technical_check(candidate)
                semantic = semantic_check(candidate) if report.get("technical_pass") is True and semantic_check else {}
                accepted = report.get("technical_pass") is True and all(semantic.get(k) is True for k in ("identity_verified", "lip_sync_verified", "voice_verified"))
                reports.append({"attempt": attempt, "technical": report, "semantic": semantic, "accepted": accepted})
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                reports.append({"attempt": attempt, "error": str(exc), "accepted": False})
                continue
            if accepted:
                with candidate.open("rb") as source, target.open("xb") as destination:
                    shutil.copyfileobj(source, destination)
                return {"accepted": True, "attempts": reports}
    return {"accepted": False, "attempts": reports}
