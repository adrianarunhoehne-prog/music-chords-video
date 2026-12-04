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


# --- several original layers (owner decision per episode) ------------------------------------
#
# episode.json:
#   "originalLayers": {
#     "decision": "<owner's words>", "fadeOutSec": 1.9, "crossfadeSec": 0.01,
#     "layers": [
#       {"id": "riff", "stems": ["work/stems6/guitar.wav"], "block": {"songStart": 34.617, "songEnd": 49.85},
#        "sections": ["s2", "s3", "s4"], "levelVsBedLu": -1.0},
#       {"id": "band", "stems": ["work/stems6/drums.wav", ...], "follow": true, "sections": ["s3", "s4"],
#        "levelVsBedLu": 1.0, "gainGroup": "original"},
#       {"id": "vocals", "stems": ["work/stems6/vocals.wav"], "follow": true, "sections": ["s4"],
#        "gainGroup": "original", "pickupBeats": 0.25}]}
#
# block:  a fixed span of the song (song seconds), placed at the start of each listed section and
#         repeated until the section ends (a looped riff).
# follow: the section's own bars (music.json sourceStart/End, excerpt time) taken from the stem at
#         song time = excerpt start (work/import.json) + source time.
# Stems are in song time (separated from the whole song). Every layer fades out over the last
# fadeOutSec of the loop, so the loop restarts with the reconstruction alone. Layers of one
# gainGroup share the gain of the group's first layer with levelVsBedLu (the original balance
# between them is kept); a layer's level is measured against the bed plus the layers before it.


def _load_stems(ep_dir: Path, stems: list[str], song_a: float, song_b: float, sr: int) -> tuple[np.ndarray, float]:
    """Sum of stems between song_a and song_b (+-1 s margin), resampled; returns (audio, its song start)."""
    import soundfile as sf
    total = None
    for rel in stems:
        info = sf.info(str(Path(ep_dir) / rel))
        a = max(0, int((song_a - 1.0) * info.samplerate))
        b = min(info.frames, int((song_b + 1.0) * info.samplerate))
        y, sr_in = sf.read(str(Path(ep_dir) / rel), start=a, stop=b, always_2d=True, dtype="float64")
        if y.shape[1] == 1:
            y = np.repeat(y, 2, axis=1)
        y = _resample(y, sr_in, sr)
        t0 = a / sr_in
        total = y if total is None else total[:len(y)] + y[:len(total)]
    return total, t0


def _place(out: np.ndarray, src: np.ndarray, src_t0: float, song_a: float, song_b: float, dst: float,
           dst_end: float, sr: int, xf: int, joined: bool) -> None:
    """Add src[song_a:song_b] at dst (cut at dst_end). A placement joined to the previous one
    crossfades with it (equal power, xf samples centred on the joint); a free start gets a 5 ms
    fade-in. Every placement runs xf/2 past its end, fading out (the other half of a joint)."""
    a = int(round((song_a - src_t0) * sr))
    b = int(round((song_b - src_t0) * sr))
    d = int(round(dst * sr))
    n = min(b - a, min(int(round(dst_end * sr)), len(out)) - d)
    if n <= 0:
        return
    h = xf // 2
    pre = min(h, a, d) if joined else 0
    post = max(0, min(h, len(src) - (a + n), len(out) - (d + n)))
    seg = src[a - pre:a + n + post].copy()
    if pre:
        seg[:2 * pre] *= np.sqrt(_ramp(2 * pre))[:, None]
    else:
        k = min(len(seg), int(0.005 * sr))
        seg[:k] *= _ramp(k)[:, None]
    if post:
        seg[len(seg) - 2 * post:] *= np.sqrt(_ramp(2 * post))[::-1, None]
    out[d - pre:d - pre + len(seg)] += seg


def build_original_layers(music: dict, ep_dir: Path, cfg: dict, sr: int, bed: np.ndarray,
                          excerpt_song_start: float) -> tuple[np.ndarray, list[dict]]:
    """(sum of all original layers on the loop timeline, info per layer). `bed` = the
    reconstruction mix (n_main x 2), used for levelling."""
    from .effects import loudness_lufs
    dur = music["timebase"]["durationSec"]
    n_main = int(round(dur * sr))
    beat = 60.0 / music["tempo"]["bpm"]
    xf = int(float(cfg.get("crossfadeSec", 0.01)) * sr)
    secs = {s["id"]: s for s in music.get("sections") or []}
    fade = int(float(cfg.get("fadeOutSec", 1.9)) * sr)
    total = np.zeros((n_main, 2))
    groups: dict[str, float] = {}
    infos = []
    for L in cfg["layers"]:
        out = np.zeros((n_main, 2))
        active = [secs[i] for i in L["sections"]]
        placed = []
        if L.get("block"):
            ba, bb = float(L["block"]["songStart"]), float(L["block"]["songEnd"])
            src, t0 = _load_stems(ep_dir, L["stems"], ba, bb, sr)
            prev_end = None
            for s in active:
                t = s["start"]
                while t < s["end"] - 1e-6:
                    _place(out, src, t0, ba, bb, t, s["end"], sr, xf, joined=prev_end is not None and abs(prev_end - t) < 1e-3)
                    placed.append({"section": s["id"], "start": round(t, 6), "songStart": ba,
                                   "songEnd": round(min(bb, ba + s["end"] - t), 6)})
                    prev_end = min(s["end"], t + bb - ba)
                    t += bb - ba
        else:
            spans = [(excerpt_song_start + s["sourceStart"], excerpt_song_start + s["sourceEnd"]) for s in active]
            pick = float(L.get("pickupBeats", 0.0)) * beat
            src, t0 = _load_stems(ep_dir, L["stems"], min(a for a, _ in spans) - pick, max(b for _, b in spans), sr)
            prev_end = None
            for i, (s, (a, b)) in enumerate(zip(active, spans)):
                p = pick if i == 0 else 0.0
                _place(out, src, t0, a - p, b, s["start"] - p, s["end"], sr, xf,
                       joined=prev_end is not None and abs(prev_end - s["start"]) < 1e-3)
                placed.append({"section": s["id"], "start": round(s["start"] - p, 6), "songStart": round(a - p, 6),
                               "songEnd": round(b, 6)})
                prev_end = s["end"]
        if fade:
            out[n_main - fade:] *= _ramp(fade)[::-1, None]
        grp = L.get("gainGroup")
        if grp in groups:
            gain_db = groups[grp]
        else:
            act = np.flatnonzero(np.abs(out).max(axis=1) > 1e-6)
            a, b = act[0], max(act[0] + sr, act[-1] - fade)
            ref = bed[a:b] + total[a:b]
            gain_db = (loudness_lufs(ref, sr) + float(L.get("levelVsBedLu", 0.0))) - loudness_lufs(out[a:b], sr)
            if grp:
                groups[grp] = gain_db
        out *= 10 ** (gain_db / 20)
        total += out
        infos.append({"id": L["id"], "stems": L["stems"], "sections": L["sections"], "placed": placed,
                      "gainDb": round(gain_db, 2), "levelVsBedLu": L.get("levelVsBedLu"), "gainGroup": grp,
                      "from": placed[0]["start"] if placed else None, "to": round(dur, 6), "cleared": False})
    return total, infos
