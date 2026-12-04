"""Measured comparison of a reconstruction with the original section (sound design check).

The original is a full mix with vocals and drums; the reconstruction has neither. So this is a
guide, not a match score:

* drums are reduced with harmonic/percussive separation (HPSS) before measuring;
* the vocal sits in about 200 Hz–5 kHz and in the centre, so in the original that range is
  louder and narrower than its instruments alone – read those numbers with that in mind;
* below 250 Hz there is no vocal: the low-end shape (sub vs. bass vs. upper bass) compares the
  bass sounds fairly directly.

Measured on both files: harmonic band levels relative to the whole (dB), spectral centroid of the
harmonic part above 250 Hz, stereo width (side/mid, dB) per range, and how far the level falls
0.25–0.6 s into each stop (a proxy for how much reverb tail is heard).
"""
from __future__ import annotations

import numpy as np

BANDS = {"sub_30_60": (30, 60), "low_60_120": (60, 120), "upperbass_120_250": (120, 250),
         "lowmid_250_500": (250, 500), "mid_500_2k": (500, 2000), "presence_2k_5k": (2000, 5000),
         "air_5k_12k": (5000, 12000)}


def _load(path, sr: int = 48000) -> np.ndarray:
    import librosa
    y, _ = librosa.load(str(path), sr=sr, mono=False)
    return np.stack([y, y]) if y.ndim == 1 else y


def profile(path, *, gaps: list[tuple[float, float]] | None = None, sr: int = 48000) -> dict:
    import librosa
    y = _load(path, sr)
    mid, side = (y[0] + y[1]) / 2, (y[0] - y[1]) / 2
    n_fft, hop = 4096, 1024
    M = librosa.stft(mid, n_fft=n_fft, hop_length=hop)
    S = librosa.stft(side, n_fft=n_fft, hop_length=hop)
    H, P = librosa.decompose.hpss(np.abs(M), margin=1.0)
    mask = H ** 2 / (H ** 2 + P ** 2 + 1e-12)
    pm = (np.abs(M) ** 2) * mask
    ps = (np.abs(S) ** 2) * mask
    f = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    sel = lambda lo, hi: (f >= lo) & (f < hi)
    total = pm[sel(30, 12000)].sum()
    bands = {k: round(float(10 * np.log10(pm[sel(*b)].sum() / total + 1e-12)), 2) for k, b in BANDS.items()}
    spec = pm[sel(250, 12000)].sum(axis=1)
    centroid = float((f[sel(250, 12000)] * spec).sum() / (spec.sum() + 1e-12))
    width = {}
    for name, (lo, hi) in {"low_30_250": (30, 250), "mid_250_5k": (250, 5000), "high_5k_12k": (5000, 12000)}.items():
        width[name] = round(float(10 * np.log10(ps[sel(lo, hi)].sum() / (pm[sel(lo, hi)].sum() + 1e-12) + 1e-12)), 2)
    out = {"bandsDb": bands, "centroidHz": round(centroid), "widthDb": width}
    if gaps:
        env = np.sqrt(np.convolve((mid ** 2), np.ones(int(0.05 * sr)) / int(0.05 * sr), mode="same"))
        drops = []
        for a, b in gaps:
            if b - a < 0.7:
                continue
            before = env[int((a - 0.5) * sr):int(a * sr)].mean()
            after = env[int((a + 0.25) * sr):int((a + 0.6) * sr)].mean()
            drops.append(round(float(20 * np.log10(after / (before + 1e-12) + 1e-12)), 1))
        out["stopTailDb"] = drops
    return out


def gaps_of(music: dict, min_len: float = 0.7) -> list[tuple[float, float]]:
    """Stops in music.json (time between one chord's end and the next chord's start)."""
    ch = sorted(music["chords"], key=lambda c: c["start"])
    return [(a["end"], b["start"]) for a, b in zip(ch, ch[1:]) if b["start"] - a["end"] >= min_len]


def compare(original, reconstruction, music: dict) -> dict:
    g = gaps_of(music)
    o, r = profile(original, gaps=g), profile(reconstruction, gaps=g)
    diff = {"bandsDb": {k: round(r["bandsDb"][k] - o["bandsDb"][k], 2) for k in BANDS},
            "centroidHz": r["centroidHz"] - o["centroidHz"],
            "widthDb": {k: round(r["widthDb"][k] - o["widthDb"][k], 2) for k in o["widthDb"]}}
    return {"original": o, "reconstruction": r, "reconstructionMinusOriginal": diff,
            "caveat": "the original contains vocals and drums (drums reduced by HPSS); mid-range level and "
                      "width of the original include the vocal; below 250 Hz the comparison is direct"}
