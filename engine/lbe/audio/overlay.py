"""Original vocal overlay (owner decision per episode, see docs/DECISIONS.md).

A vocal stem separated from the local source excerpt (scripts/separate_vocals.py) is placed on the
loop's timeline in the bar order of music.json (the sections' sourceStart/sourceEnd), from a given
section to the end, with an optional pickup taken from just before that section in the source. It
fades out before the loop seam, so the loop restarts without vocals.

THIS IS ORIGINAL RECORDED AUDIO. It is used only when the episode's `vocalOverlay` records the
owner's decision; the stem stays in the git-ignored work folder; audio and video QA report it.

episode.json:
    "vocalOverlay": {"stem": "work/vocals/vocals_excerpt.wav", "fromSection": 1, "pickupBeats": 1,
                     "fadeOutSec": 1.8, "vocalVsBedLu": -1.0, "decision": "..."}
"""
from __future__ import annotations

from math import gcd
from pathlib import Path

import numpy as np


def _resample(y: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out:
        return y
    from scipy.signal import resample_poly
    g = gcd(sr_in, sr_out)
    return resample_poly(y, sr_out // g, sr_in // g, axis=0)


def _ramp(n: int) -> np.ndarray:
    return 0.5 - 0.5 * np.cos(np.linspace(0.0, np.pi, max(n, 1)))


def build_overlay(music: dict, ep_dir: Path, cfg: dict, sr: int) -> tuple[np.ndarray, dict]:
    """(n_main x 2 array on the loop timeline, info). Raises if the stem or the bar plan is missing."""
    import soundfile as sf
    stem_path = Path(ep_dir) / cfg["stem"]
    y, sr_in = sf.read(str(stem_path), always_2d=True, dtype="float64")
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    y = _resample(y, sr_in, sr)
    secs = [s for s in music.get("sections") or [] if "sourceStart" in s]
    first = int(cfg.get("fromSection", 0))
    if not secs or first >= len(secs):
        raise ValueError("vocalOverlay needs a bar plan (lbe arrange --bars) and a valid fromSection")
    dur = music["timebase"]["durationSec"]
    n_main = int(round(dur * sr))
    out = np.zeros((n_main, 2))
    beat = 60.0 / music["tempo"]["bpm"]
    pickup = float(cfg.get("pickupBeats", 0)) * beat
    placed = []
    for i, s in enumerate(secs[first:]):
        src_a, src_b = s["sourceStart"], s["sourceEnd"]
        dst_a = s["start"]
        if i == 0 and pickup > 0:          # the vocal entry before the section's downbeat
            src_a, dst_a = src_a - pickup, dst_a - pickup
        a, b = int(round(src_a * sr)), int(round(src_b * sr))
        seg = y[max(a, 0):min(b, len(y))]
        d = int(round(dst_a * sr)) + max(0, -a)
        seg = seg[:max(0, min(len(seg), n_main - d, int(round(s["end"] * sr)) - d))]
        if i == 0:                         # short fade-in so the entry has no click
            k = min(len(seg), int(0.01 * sr))
            seg = seg.copy()
            seg[:k] *= _ramp(k)[:, None]
        out[d:d + len(seg)] += seg
        placed.append({"section": s.get("label"), "start": round(d / sr, 6), "sourceStart": round(src_a, 6),
                       "sourceEnd": round(src_b, 6)})
    k = int(float(cfg.get("fadeOutSec", 1.8)) * sr)
    out[n_main - k:] *= _ramp(k)[::-1, None]
    start = placed[0]["start"]
    info = {"type": "original vocals (separated stem)", "stem": cfg["stem"], "from": start, "to": round(dur, 6),
            "fadeOutSec": float(cfg.get("fadeOutSec", 1.8)), "pickupBeats": float(cfg.get("pickupBeats", 0)),
            "placed": placed, "decision": cfg.get("decision", ""), "cleared": False}
    return out, info


def level_overlay(bed: np.ndarray, vox: np.ndarray, sr: int, vocal_vs_bed_lu: float) -> tuple[np.ndarray, float]:
    """Scale the vocal so its loudness is `vocal_vs_bed_lu` relative to the bed where the vocal plays."""
    from .effects import loudness_lufs
    active = np.flatnonzero(np.abs(vox).max(axis=1) > 1e-6)
    if len(active) < sr:
        return vox, 0.0
    a, b = active[0], active[-1]
    lv, lb = loudness_lufs(vox[a:b], sr), loudness_lufs(bed[a:b], sr)
    gain_db = (lb + vocal_vs_bed_lu) - lv
    return vox * 10 ** (gain_db / 20), round(gain_db, 2)
