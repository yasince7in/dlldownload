"""Optional YuNet/SFace identity evaluation for single-character clips."""
import math
from pathlib import Path

def summarize(scores, expected, threshold, min_coverage=0.8):
    if not 0 < expected or len(scores)>expected or not -1 <= threshold <= 1 or not 0 < min_coverage <= 1:
        raise ValueError("Invalid evaluation parameters")
    if any(not math.isfinite(s) or not -1 <= s <= 1 for s in scores):
        raise ValueError("Invalid similarity")
    coverage = len(scores)/expected
    return {"coverage":coverage,"samples":expected,"matched_samples":len(scores),
            "minimum_similarity":min(scores) if scores else None,
            "identity_verified":bool(scores) and coverage>=min_coverage and min(scores)>=threshold}

def evaluate(video, reference, detector_model, recognizer_model, threshold, samples=16, min_coverage=0.8):
    if type(samples) is not int or not 2 <= samples <= 120:
        raise ValueError("Choose 2 to 120 samples")
    import cv2
    detector = cv2.FaceDetectorYN.create(str(Path(detector_model).resolve(strict=True)), "", (320,320))
    recognizer = cv2.FaceRecognizerSF.create(str(Path(recognizer_model).resolve(strict=True)), "")
    def embedding(frame):
        if frame is None:
            return None
        h,w = frame.shape[:2]
        detector.setInputSize((w,h))
        _,faces = detector.detect(frame)
        if faces is None or len(faces)!=1:
            return None
        return recognizer.feature(recognizer.alignCrop(frame,faces[0]))
    ref = embedding(cv2.imread(str(Path(reference).resolve(strict=True))))
    if ref is None:
        raise ValueError("Reference must contain exactly one detectable face")
    cap = cv2.VideoCapture(str(Path(video).resolve(strict=True)))
    try:
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not cap.isOpened() or count < 2:
            raise ValueError("Cannot read video frame count")
        indices = sorted({round(i*(count-1)/(samples-1)) for i in range(samples)})
        scores = []
        for index in indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES,index)
            ok,frame = cap.read()
            feature = embedding(frame) if ok else None
            if feature is not None:
                scores.append(float(recognizer.match(ref,feature,cv2.FaceRecognizerSF_FR_COSINE)))
        return summarize(scores,len(indices),threshold,min_coverage)
    finally:
        cap.release()
