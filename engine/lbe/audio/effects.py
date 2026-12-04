"""Effects and mastering: reverb, filters, compression, loudness normalisation, limiting."""
from __future__ import annotations

import numpy as np
import pyloudnorm as pyln
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt


def synthetic_ir(sr: int, decay: float = 2.8, predelay: float = 0.022, damping_hz: float = 6500.0,
                 seed: int = 7) -> np.ndarray:
    """Stereo impulse response: decorrelated noise with exponential decay and frequency-
    dependent damping (darker tail). Deterministic (fixed seed)."""
    rng = np.random.default_rng(seed)
    n = int(decay * 1.6 * sr)
    t = np.arange(n) / sr
    env = np.exp(-6.91 * t / decay)  # -60 dB at `decay`
    ir = rng.standard_normal((n, 2)) * env[:, None]
    # progressively darker: blend of full-band and low-passed noise over time
    sos = butter(2, damping_hz, "low", fs=sr, output="sos")
    dark = sosfilt(sos, ir, axis=0)
    w = np.clip(t / (decay * 0.6), 0, 1)[:, None]
    ir = ir * (1 - w) + dark * w
    fade = np.minimum(1.0, np.arange(n) / (0.004 * sr))[:, None]  # soft onset
    ir *= fade
    pre = np.zeros((int(predelay * sr), 2))
    ir = np.concatenate([pre, ir])
    ir /= np.sqrt((ir ** 2).sum(axis=0, keepdims=True))
    return ir


def reverb(x: np.ndarray, sr: int, wet: float, **ir_kw) -> np.ndarray:
    ir = synthetic_ir(sr, **ir_kw)
    hp = butter(2, 180, "high", fs=sr, output="sos")  # keep the low end dry and focused
    send = sosfilt(hp, x, axis=0)
    w = np.stack([fftconvolve(send[:, c], ir[:, c])[: len(x)] for c in range(2)], axis=1)
    return x + wet * w


def highpass(x: np.ndarray, sr: int, hz: float, order: int = 2) -> np.ndarray:
    return sosfilt(butter(order, hz, "high", fs=sr, output="sos"), x, axis=0)


def compress(x: np.ndarray, sr: int, threshold_db: float = -18.0, ratio: float = 2.0,
             attack: float = 0.02, release: float = 0.25) -> np.ndarray:
    """Gentle stereo-linked RMS compressor (glue). Smoothed gain computer."""
    level = np.sqrt(np.mean(x ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(level)
    over = np.maximum(0.0, db - threshold_db)
    target = -over * (1 - 1 / ratio)
    # one-pole smoothing on a decimated grid (speed); the coefficients are per HOP, so the
    # time constants are the real attack/release times (a per-sample coefficient applied once
    # per hop would make them 64x slower and break the circular loop processing)
    hop = 64
    a = np.exp(-hop / (attack * sr))
    r = np.exp(-hop / (release * sr))
    g = np.empty_like(target)
    prev = 0.0
    for i in range(0, len(target), hop):
        tval = target[i:i + hop].min()
        coef = a if tval < prev else r
        prev = coef * prev + (1 - coef) * tval
        g[i:i + hop] = prev
    return x * (10 ** (g / 20))[:, None]


def true_peak_db(x: np.ndarray, oversample: int = 4) -> float:
    up = resample_poly(x, oversample, 1, axis=0)
    return float(20 * np.log10(np.max(np.abs(up)) + 1e-12))


def limit(x: np.ndarray, sr: int, ceiling_db: float = -1.0, lookahead: float = 0.005,
          release: float = 0.08) -> np.ndarray:
    """Look-ahead peak limiter on a 4x-oversampled peak estimate (true-peak aware)."""
    ceiling = 10 ** (ceiling_db / 20)
    up = resample_poly(np.abs(x), 4, 1, axis=0)
    peak = np.max(up.reshape(-1, 4, 2).max(axis=2), axis=1)[: len(x)]
    if len(peak) < len(x):
        peak = np.pad(peak, (0, len(x) - len(peak)))
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    la = max(1, int(lookahead * sr))
    # look-ahead: minimum over the upcoming window
    padded = np.concatenate([need, np.ones(la)])
    from numpy.lib.stride_tricks import sliding_window_view
    gmin = sliding_window_view(padded, la + 1).min(axis=1)[: len(x)]
    rel = np.exp(-1 / (release * sr))
    g = np.empty_like(gmin)
    cur = 1.0
    for i in range(len(gmin)):
        v = gmin[i]
        cur = v if v < cur else rel * cur + (1 - rel) * v
        g[i] = cur
    return x * g[:, None]


def loudness_lufs(x: np.ndarray, sr: int) -> float:
    return float(pyln.Meter(sr).integrated_loudness(x))


def master(x: np.ndarray, sr: int, target_lufs: float = -14.0, ceiling_db: float = -1.0,
           *, loop: bool = False, preroll_sec: float = 3.0) -> tuple[np.ndarray, dict]:
    """HPF -> glue compression -> loudness gain -> true-peak limiter.

    loop=True processes the signal circularly: the last `preroll_sec` are prepended so
    filter, compressor and limiter states at sample 0 equal their states at the end.
    Without this the fresh processor state creates an audible jump at the loop seam.
    """
    pre = int(preroll_sec * sr) if loop else 0
    pre = min(pre, len(x) - 1)
    work = np.concatenate([x[len(x) - pre:], x]) if pre else x
    work = highpass(work, sr, 28.0)
    work = compress(work, sr)
    lufs_in = loudness_lufs(work[pre:], sr)
    gain_db = target_lufs - lufs_in
    work = work * 10 ** (gain_db / 20)
    work = limit(work, sr, ceiling_db=ceiling_db - 0.2)
    return work[pre:], {"lufsBeforeGain": round(lufs_in, 2), "gainDb": round(gain_db, 2),
                        "circularProcessing": bool(pre)}


def wrap_tail(x: np.ndarray, n_main: int, fade: int = 0) -> np.ndarray:
    """Seamless loop: fold everything after n_main back onto the beginning."""
    main = x[:n_main].copy()
    tail = x[n_main:]
    k = min(len(tail), n_main)
    main[:k] += tail[:k]
    return main
