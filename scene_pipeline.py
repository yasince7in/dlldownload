"""Local scene orchestration using operator-installed engines."""
from pathlib import Path
import tempfile
from voice import synthesize
from lip_sync import synchronize
from semantic_quality import evaluate_semantics
from repair import repair_scene

def produce_scene(render_clip, dialogue, voice_model, reference, lip_engine,
                  quality_engine, thresholds, output, attempts=3, speech_check=None):
    """render_clip(attempt, path) must generate a fresh video at path."""
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        audio = synthesize(dialogue, voice_model, root / "speech.wav")
        speech_report = speech_check(audio, dialogue) if speech_check else None
        if speech_report is not None and speech_report.get("dialogue_pass") is not True:
            return {"accepted": False, "speech": speech_report, "attempts": []}
        def render(attempt, candidate):
            raw = root / f"raw-{attempt}.mp4"
            render_clip(attempt, raw)
            synchronize(raw, audio, candidate, lip_engine)
        def check(candidate):
            report = evaluate_semantics(candidate, reference, audio, quality_engine, thresholds)
            if speech_check:
                final_speech = speech_check(candidate, dialogue)
                report["dialogue"] = final_speech
                if final_speech.get("dialogue_pass") is not True:
                    report["voice_verified"] = False
            return report
        result = repair_scene(render, output, check, attempts=attempts)
        if speech_report is not None:
            result["speech"] = speech_report
        return result
