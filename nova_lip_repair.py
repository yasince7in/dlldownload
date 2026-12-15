"""Compare repair candidates without replacing the original clip."""
import math

def score(evidence):
    if evidence.get("status")!="measured":
        return None
    a=evidence.get("speech_motion_fraction")
    b=evidence.get("silence_motion_fraction")
    if not all(isinstance(x,(int,float)) and math.isfinite(x) and 0<=x<=1 for x in (a,b)):
        return None
    if min(evidence.get("speech_samples",0),evidence.get("silence_samples",0))<10:
        return None
    return a-b

def prefer_candidate(original,candidate,minimum_gain=0.15):
    """Advisory only: motion correlation is not verified lip synchronization."""
    if not math.isfinite(minimum_gain) or not 0<minimum_gain<=2:
        raise ValueError("Invalid minimum gain")
    if not candidate.get("accepted") or not original.get("accepted"):
        return False
    original_speech=original.get("speech") or {}
    candidate_speech=candidate.get("speech") or {}
    if original_speech:
        if not candidate_speech.get("accepted"):
            return False
        before=original_speech.get("word_error_rate")
        after=candidate_speech.get("word_error_rate")
        if not all(isinstance(x,(int,float)) and math.isfinite(x) and x>=0 for x in (before,after)) or after>before:
            return False
    a=score(original.get("av_alignment",{}))
    b=score(candidate.get("av_alignment",{}))
    return a is not None and b is not None and b-a>=minimum_gain


def trial(original, verdict, render, review):
    """Run one isolated advisory repair; never overwrite the original."""
    from pathlib import Path
    import tempfile
    import shutil
    source=Path(original).resolve(strict=True)
    folder=Path(tempfile.mkdtemp(prefix="lip_trial_",dir=source.parent))
    keep=False
    try:
        staged=folder/"source.mp4"
        candidate=folder/"candidate.mp4"
        shutil.copyfile(source,staged)
        render(staged,candidate)
        if not candidate.is_file() or candidate.is_symlink() or not candidate.stat().st_size:
            return None
        assessment=review(candidate)
        if prefer_candidate(verdict,assessment):
            staged.unlink()
            keep=True
            return candidate,assessment
        return None
    finally:
        if not keep:
            shutil.rmtree(folder,ignore_errors=True)
