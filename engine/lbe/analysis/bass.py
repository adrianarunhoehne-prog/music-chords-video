"""Bass analysis: bass pitch class and octave per chord segment, inversion decisions.

Two independent estimates:
* bass chroma (CQT C1..B2) energy per segment  -> pitch class + salience share
* pYIN f0 on a 250 Hz low-passed signal        -> MIDI note (octave) where voiced
"""
from __future__ import annotations

import numpy as np
import librosa
from scipy.signal import butter, sosfiltfilt


def bass_f0(y: np.ndarray, sr: int, hop: int = 512) -> tuple[np.ndarray, np.ndarray]:
    lp = sosfiltfilt(butter(4, 250, "low", fs=sr, output="sos"), y)
    f0, voiced, prob = librosa.pyin(lp, fmin=librosa.note_to_hz("E1"), fmax=librosa.note_to_hz("E3"),
                                    sr=sr, hop_length=hop, frame_length=4096)
    times = librosa.times_like(f0, sr=sr, hop_length=hop)
    midi = np.where(voiced, librosa.hz_to_midi(np.nan_to_num(f0, nan=1.0)), np.nan)
    return times, midi


def segment_bass(segment: dict, f0_times: np.ndarray | None, f0_midi: np.ndarray | None) -> dict:
    ch = np.array(segment["bassChroma"])
    share = ch / max(ch.sum(), 1e-9)
    pc = int(np.argmax(share))
    out = {"pcChroma": pc, "chromaShare": round(float(share[pc]), 3), "midi": None, "pcF0": None,
           "voicedRatio": 0.0}
    if f0_times is not None:
        m = (f0_times >= segment["start"]) & (f0_times < segment["end"])
        vals = f0_midi[m]
        voiced = vals[~np.isnan(vals)]
        out["voicedRatio"] = round(float(len(voiced) / max(1, m.sum())), 3)
        if len(voiced) >= 3:
            rounded = np.round(voiced).astype(int)
            vals_u, counts = np.unique(rounded, return_counts=True)
            midi = int(vals_u[np.argmax(counts)])
            out["midi"] = midi
            out["pcF0"] = midi % 12
    agree = out["pcF0"] is None or out["pcF0"] == out["pcChroma"]
    out["agreement"] = agree
    out["pc"] = out["pcF0"] if (out["pcF0"] is not None and out["voicedRatio"] > 0.4) else pc
    return out


def inversion_decision(root_pc: int, chord_pcs: list[int], bass: dict) -> dict:
    """Decide root position vs. inversion vs. non-chord bass, with the evidence."""
    b = bass["pc"]
    if b == root_pc:
        return {"bassPc": b, "type": "root", "evidence": "bass pitch class equals chord root"}
    if b in chord_pcs:
        strong = bass["chromaShare"] >= 0.25 and bass["agreement"]
        return {"bassPc": b, "type": "inversion" if strong else "inversion_weak",
                "evidence": f"bass pitch class is a chord tone (chroma share {bass['chromaShare']}, "
                            f"chroma/f0 agreement {bass['agreement']})"}
    return {"bassPc": b, "type": "non_chord_bass",
            "evidence": f"bass pitch class not in chord (share {bass['chromaShare']}): passing tone, pedal or misdetection"}
