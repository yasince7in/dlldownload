"""Compare speaker embeddings using a locally installed SpeechBrain model."""
import math
import subprocess
import tempfile
from pathlib import Path

def compare(video, audio, model_path, threshold):
    if not math.isfinite(threshold) or not -1 <= threshold <= 1:
        raise ValueError("Invalid speaker threshold")
    from speechbrain.inference.speaker import EncoderClassifier
    import torch
    model_path = Path(model_path).resolve(strict=True)
    if not model_path.is_dir():
        raise ValueError("Local model directory required")
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        model = EncoderClassifier.from_hparams(source=str(model_path), savedir=str(root / "model"), run_opts={"device":"cpu"})
        embeddings = []
        for i, source in enumerate((video,audio)):
            wav = root / f"{i}.wav"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(Path(source).resolve(strict=True)),"-vn","-ac","1","-ar","16000",str(wav)],check=True,timeout=300)
            signal = model.load_audio(str(wav))
            with torch.inference_mode():
                embeddings.append(model.encode_batch(signal.unsqueeze(0)).flatten())
        score = float(torch.nn.functional.cosine_similarity(*embeddings,dim=0))
        if not math.isfinite(score):
            raise ValueError("Invalid speaker similarity")
        return {"similarity":score,"voice_verified":score>=threshold}
