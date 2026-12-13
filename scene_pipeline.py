"""Local scene orchestration using operator-installed engines."""
from pathlib import Path
import tempfile
from voice import synthesize
from lip_sync import synchronize
from semantic_quality import evaluate_semantics
from repair import repair_scene

def produce_scene(render_clip, dialogue, voice_model, reference, lip_engine,
                  quality_engine, thresholds, output, attempts=3):
    """render_clip(attempt, path) must generate a fresh video at path."""
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        audio = synthesize(dialogue, voice_model, root / "speech.wav")
        def render(attempt, candidate):
            raw = root / f"raw-{attempt}.mp4"
            render_clip(attempt, raw)
            synchronize(raw, audio, candidate, lip_engine)
        def check(candidate):
            return evaluate_semantics(candidate, reference, audio, quality_engine, thresholds)
        return repair_scene(render, output, check, attempts=attempts)
