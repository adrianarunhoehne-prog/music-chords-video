"""Key estimation: Krumhansl-Schmuckler profiles on chroma, plus Essentia as second opinion."""
from __future__ import annotations

import numpy as np

KS_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KS_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NAMES_SHARP = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def ks_key(chroma_sum: np.ndarray) -> list[dict]:
    c = (chroma_sum - chroma_sum.mean()) / (chroma_sum.std() + 1e-9)
    res = []
    for mode, prof in (("major", KS_MAJOR), ("minor", KS_MINOR)):
        p = (prof - prof.mean()) / prof.std()
        for r in range(12):
            res.append({"tonic": NAMES_SHARP[r], "mode": mode,
                        "score": round(float(np.dot(c, np.roll(p, r)) / 12), 4)})
    res.sort(key=lambda d: -d["score"])
    return res


def essentia_key(y: np.ndarray, sr: int) -> dict | None:
    try:
        import essentia.standard as es
    except Exception:  # pragma: no cover - optional dependency
        return None
    y44 = y.astype(np.float32)
    if sr != 44100:
        import librosa
        y44 = librosa.resample(y44, orig_sr=sr, target_sr=44100)
    key, scale, strength = es.KeyExtractor(profileType="edma")(y44)
    return {"tonic": key, "mode": scale, "strength": round(float(strength), 4), "method": "essentia KeyExtractor (edma)"}


def essentia_chords(y: np.ndarray, sr: int) -> list[dict] | None:
    """Essentia ChordsDetection (major/minor vocabulary) as an independent second opinion."""
    try:
        import essentia.standard as es
    except Exception:  # pragma: no cover
        return None
    import librosa
    y44 = y.astype(np.float32) if sr == 44100 else librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=44100)
    frame, hop = 8192, 2048
    w = es.Windowing(type="blackmanharris62")
    spec = es.Spectrum()
    peaks = es.SpectralPeaks(orderBy="magnitude", magnitudeThreshold=1e-5, minFrequency=40, maxFrequency=5000, maxPeaks=60)
    hpcp = es.HPCP(size=12, referenceFrequency=440, harmonics=8, nonLinear=False, normalized="unitMax")
    frames = []
    for fr in es.FrameGenerator(y44, frameSize=frame, hopSize=hop, startFromZero=True):
        f, m = peaks(spec(w(fr)))
        frames.append(hpcp(f, m))
    if not frames:
        return []
    chords, strength = es.ChordsDetection(hopSize=hop, sampleRate=44100, windowSize=2)(np.array(frames, dtype=np.float32))
    out, t_hop = [], hop / 44100
    for i, (c, s) in enumerate(zip(chords, strength)):
        t = i * t_hop
        if out and out[-1]["symbol"] == c:
            out[-1]["end"] = t + t_hop
            out[-1]["strengths"].append(float(s))
        else:
            out.append({"symbol": c, "start": t, "end": t + t_hop, "strengths": [float(s)]})
    for o in out:
        o["strength"] = round(float(np.mean(o.pop("strengths"))), 3)
    return out
