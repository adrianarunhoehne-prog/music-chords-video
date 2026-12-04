"""Audio quality checks. Every check returns measured values plus PASS/WARNING/FAIL."""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, sosfilt

from .effects import loudness_lufs, true_peak_db


def _status(ok: bool, warn: bool = False) -> str:
    return "PASS" if ok else ("WARNING" if warn else "FAIL")


def detect_clicks(x: np.ndarray, sr: int, ratio_db: float = 18.0, floor_db: float = -50.0) -> list[float]:
    """Heuristic click finder: short high-frequency bursts far above the local HF level."""
    mono = x.mean(axis=1)
    hf = sosfilt(butter(4, 7000, "high", fs=sr, output="sos"), mono)
    win = max(1, int(0.001 * sr))
    n = len(hf) // win
    if n < 60:
        return []
    frames = np.abs(hf[: n * win]).reshape(n, win).max(axis=1)
    from scipy.ndimage import median_filter
    local = median_filter(frames, size=51, mode="nearest") + 1e-9
    db = 20 * np.log10(frames + 1e-12)
    rel = 20 * np.log10(frames / local)
    idx = np.where((rel > ratio_db) & (db > floor_db))[0]
    times, last = [], -1.0
    for i in idx:
        t = i * win / sr
        if t - last > 0.05:
            times.append(round(t, 3))
        last = t
    return times


def _seam_metrics(x: np.ndarray, sr: int, center: int) -> dict:
    """Level change and largest sample step in a +-50 ms window around `center` (circular)."""
    n = int(0.05 * sr)
    idx = (np.arange(center - n, center + n)) % len(x)
    w = x[idx]
    a = np.sqrt(np.mean(w[:n] ** 2)) + 1e-12
    b = np.sqrt(np.mean(w[n:] ** 2)) + 1e-12
    steps = np.abs(np.diff(w, axis=0)).max(axis=1)
    return {"levelDeltaDb": round(float(20 * np.log10(b / a)), 2),
            "maxSampleStep": round(float(steps.max()), 4),
            "stepAtCenter": round(float(steps[n - 1]), 4)}


def analyze(x: np.ndarray, sr: int, *, target_lufs: float = -14.0, loop: bool = False,
            expected_start_sec: float = 0.0, seam_reference_secs: list[float] | None = None) -> dict:
    res: dict = {}
    peak = float(np.max(np.abs(x)))
    peak_db = 20 * np.log10(peak + 1e-12)
    clipped = int(np.sum(np.abs(x) >= 0.9999))
    res["clipping"] = {"samplePeakDb": round(peak_db, 2), "clippedSamples": clipped, "status": _status(clipped == 0)}
    tp = true_peak_db(x)
    res["truePeak"] = {"dbTP": round(tp, 2), "limit": -1.0, "status": _status(tp <= -0.9, tp <= 0.0)}
    lufs = loudness_lufs(x, sr)
    res["loudness"] = {"integratedLufs": round(lufs, 2), "target": target_lufs,
                       "status": _status(abs(lufs - target_lufs) <= 1.0, abs(lufs - target_lufs) <= 2.0)}
    dc = float(np.abs(x.mean(axis=0)).max())
    res["dcOffset"] = {"value": round(dc, 6), "status": _status(dc < 1e-3)}
    l, r = x[:, 0], x[:, 1]
    corr = float(np.corrcoef(l, r)[0, 1]) if np.std(l) > 0 and np.std(r) > 0 else 1.0
    mono = (l + r) / 2
    mono_lufs = loudness_lufs(np.stack([mono, mono], axis=1), sr)
    res["monoCompatibility"] = {"lrCorrelation": round(corr, 3), "monoLoudnessDeltaDb": round(mono_lufs - lufs, 2),
                                "status": _status(corr > 0.2 and (mono_lufs - lufs) > -3.0, corr > 0.0)}
    spec = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1 / sr)
    tot = spec.sum() + 1e-12
    bands = {"sub_20_60": (20, 60), "bass_60_250": (60, 250), "lowmid_250_1k": (250, 1000),
             "mid_1k_4k": (1000, 4000), "high_4k_16k": (4000, 16000)}
    shares = {k: round(float(spec[(freqs >= a) & (freqs < b)].sum() / tot), 4) for k, (a, b) in bands.items()}
    low = shares["sub_20_60"] + shares["bass_60_250"]
    res["frequencyBalance"] = {"energyShare": shares,
                               "status": _status(0.15 <= low <= 0.75 and shares["high_4k_16k"] < 0.2,
                                                 0.08 <= low <= 0.85)}
    clicks = detect_clicks(x, sr)
    res["clicks"] = {"count": len(clicks), "times": clicks[:20], "status": _status(len(clicks) == 0, len(clicks) <= 3),
                     "method": "heuristic HF-burst detector; confirm by listening"}
    thr = 10 ** (-50 / 20)
    first = int(np.argmax(np.abs(mono) > thr)) if np.any(np.abs(mono) > thr) else len(mono)
    t_first = first / sr
    res["immediateStart"] = {"firstSignalSec": round(t_first, 4),
                             "status": _status(t_first <= expected_start_sec + 0.05)}
    if loop:
        # The seam (end -> start) must behave like an ordinary interior chord change. A single
        # 50 ms window is noisy (detuned oscillators beat, so short-window RMS varies by about
        # ±1 dB), so the seam is compared with the spread of ALL interior chord changes.
        seam = _seam_metrics(x, sr, 0)
        refs = [_seam_metrics(x, sr, int(round(t * sr))) for t in (seam_reference_secs or [])]
        if refs:
            lv = [r["levelDeltaDb"] for r in refs]
            st = [r["maxSampleStep"] for r in refs]
            lo, hi = min(lv) - 1.0, max(lv) + 1.0
            ok_lvl = lo <= seam["levelDeltaDb"] <= hi
            ok_step = seam["maxSampleStep"] <= 1.25 * max(st)
            interior = {"changes": len(refs), "levelDeltaDbRange": [round(min(lv), 2), round(max(lv), 2)],
                        "maxSampleStepMax": round(max(st), 4)}
        else:
            ok_lvl, ok_step = True, seam["maxSampleStep"] <= 0.1
            interior = None
        res["loopSeam"] = {"seam": seam, "interior": interior,
                           "rule": "seam level change within interior range ± 1 dB; seam max sample step ≤ 1.25 × interior max",
                           "status": _status(ok_step and ok_lvl, ok_step)}
    res["durationSec"] = round(len(x) / sr, 6)
    worst = [v["status"] for v in res.values() if isinstance(v, dict) and "status" in v]
    res["overall"] = "FAIL" if "FAIL" in worst else ("WARNING" if "WARNING" in worst else "PASS")
    return res


def phone_speaker_check(stems: dict, sr: int, *, bass_id: str = "bass", max_bass_deficit_db: float = 18.0) -> dict:
    """Small phone speakers reproduce little below ~250 Hz. Simulated speaker = 4th-order HPF
    250 Hz + LPF 9 kHz. Measures how far the bass layer falls behind the loudest other layer
    through that speaker (the musical bass line, e.g. inversions, must stay audible).
    A model, not a measurement of a real phone."""
    from scipy.signal import butter, sosfilt
    hp = butter(4, 250, "high", fs=sr, output="sos")
    lp = butter(2, 9000, "low", fs=sr, output="sos")

    def phone(x):
        return sosfilt(lp, sosfilt(hp, x, axis=0), axis=0)

    levels = {k: round(loudness_lufs(phone(v), sr), 2) for k, v in stems.items() if np.max(np.abs(v)) > 1e-6}
    if bass_id not in levels or len(levels) < 2:
        return {"status": "NOT TESTED", "detail": "no bass layer or nothing to compare"}
    others = max(v for k, v in levels.items() if k != bass_id)
    deficit = round(others - levels[bass_id], 2)
    return {"phoneLufsByLayer": levels, "bassDeficitDb": deficit, "threshold": max_bass_deficit_db,
            "status": _status(deficit <= max_bass_deficit_db, warn=deficit <= max_bass_deficit_db + 6),
            "method": "simulated phone speaker (HPF 250 Hz / LPF 9 kHz); confirm on a real phone"}
