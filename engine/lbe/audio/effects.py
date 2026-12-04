"""Effects and mastering: reverb, filters, compression, loudness normalisation, limiting."""
from __future__ import annotations

import numpy as np
import pyloudnorm as pyln
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt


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


def _loop_rate(rate: float, loop_len: float | None) -> float:
    """LFO rate rounded to a whole number of cycles per loop, so modulation is seamless at the seam."""
    return max(1, round(rate * loop_len)) / loop_len if loop_len else rate


def _mod_delay(x: np.ndarray, sr: int, delay_ms: np.ndarray) -> np.ndarray:
    """Fractional (linear-interpolated) delay of a mono signal by a per-sample delay in ms."""
    n = len(x)
    idx = np.arange(n) - delay_ms * sr / 1000.0
    i0 = np.floor(idx).astype(np.int64)
    frac = idx - i0
    valid0 = (i0 >= 0) & (i0 < n)
    valid1 = (i0 + 1 >= 0) & (i0 + 1 < n)
    a = np.where(valid0, x[np.clip(i0, 0, n - 1)], 0.0)
    b = np.where(valid1, x[np.clip(i0 + 1, 0, n - 1)], 0.0)
    return a * (1 - frac) + b * frac


def chorus(x: np.ndarray, sr: int, *, mix: float = 0.4, delay_ms: float = 7.5, depth_ms: float = 1.8,
           rate: float = 0.5, loop_len: float | None = None) -> np.ndarray:
    """Subtle stereo chorus (classic two-channel, opposite-phase modulated delay). Dry level is
    kept; left and right are modulated in opposite phase, so the mono sum stays close to the dry
    signal plus a gently moving copy."""
    t = np.arange(len(x)) / sr
    lfo = np.sin(2 * np.pi * _loop_rate(rate, loop_len) * t)
    out = np.empty_like(x)
    for ch, sign in ((0, 1.0), (1, -1.0)):
        wet = _mod_delay(x[:, ch], sr, delay_ms + sign * depth_ms * lfo)
        out[:, ch] = (x[:, ch] + mix * wet) / (1 + mix)
    return out


def ensemble(x: np.ndarray, sr: int, *, mix: float = 0.7, delay_ms: float = 9.0, slow_ms: float = 1.6,
             fast_ms: float = 0.35, slow_rate: float = 0.6, fast_rate: float = 5.8,
             loop_len: float | None = None) -> np.ndarray:
    """String-machine ensemble: three modulated delay taps 120° apart (slow + fast LFO), spread
    over left and right."""
    t = np.arange(len(x)) / sr
    sr_, fr_ = _loop_rate(slow_rate, loop_len), _loop_rate(fast_rate, loop_len)
    mono = x.mean(axis=1)
    taps = [_mod_delay(mono, sr, delay_ms + slow_ms * np.sin(2 * np.pi * sr_ * t + k * 2 * np.pi / 3)
                       + fast_ms * np.sin(2 * np.pi * fr_ * t + k * 2 * np.pi / 3)) for k in range(3)]
    left = (taps[0] + 0.5 * taps[1]) / 1.5
    right = (taps[2] + 0.5 * taps[1]) / 1.5
    wet = np.stack([left, right], axis=1)
    return (x * (1 - mix) + wet * mix)


def amp(x: np.ndarray, sr: int, *, drive: float = 2.0, bias: float = 0.08, pre_highpass_hz: float = 90.0,
        mid_hz: float = 900.0, mid_db: float = 2.0) -> np.ndarray:
    """Guitar amp stage: pre high-pass, mid push, asymmetric tanh soft clipping (even + odd
    harmonics), level matched so `drive` changes the colour, not the loudness."""
    from scipy.signal import iirpeak
    x = highpass(x, sr, pre_highpass_hz)
    if mid_db:
        b, a = iirpeak(mid_hz, 0.9, fs=sr)
        x = x + (10 ** (mid_db / 20) - 1) * lfilter(b, a, x, axis=0)
    rms_in = np.sqrt(np.mean(x ** 2)) + 1e-12
    xn = x / (np.max(np.abs(x)) + 1e-12)
    y = np.tanh(drive * xn + bias) - np.tanh(bias)
    y = highpass(y, sr, 20.0)                      # remove the DC the asymmetry adds
    return y * rms_in / (np.sqrt(np.mean(y ** 2)) + 1e-12)


def peaking(x: np.ndarray, sr: int, hz: float, db: float, q: float = 1.0) -> np.ndarray:
    """RBJ peaking EQ (boost or cut)."""
    if not db:
        return x
    A = 10 ** (db / 40)
    w = 2 * np.pi * hz / sr
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return lfilter(b / a[0], a / a[0], x, axis=0)


def cabinet(x: np.ndarray, sr: int, *, highpass_hz: float = 85.0, lowpass_hz: float = 4200.0,
            presence_hz: float = 2200.0, presence_db: float = 3.0, lowpass_order: int = 4,
            resonance_hz: float = 110.0, resonance_db: float = 0.0, dip_hz: float = 450.0,
            dip_db: float = 0.0) -> np.ndarray:
    """Speaker-cabinet filter: 2nd-order high-pass, optional low resonance and low-mid dip (a
    closed 4x12 box), presence peak, steep low-pass (guitar speakers roll off above a few kHz)."""
    from scipy.signal import iirpeak
    x = highpass(x, sr, highpass_hz)
    x = peaking(x, sr, resonance_hz, resonance_db, 1.3)
    x = peaking(x, sr, dip_hz, dip_db, 0.9)
    if presence_db:
        b, a = iirpeak(presence_hz, 1.2, fs=sr)
        x = x + (10 ** (presence_db / 20) - 1) * lfilter(b, a, x, axis=0)
    return sosfilt(butter(lowpass_order, lowpass_hz, "low", fs=sr, output="sos"), x, axis=0)


def highgain_amp(x: np.ndarray, sr: int, *, tight_hz: float = 600.0, tight_db: float = 6.0, gain1: float = 12.0,
                 gain2: float = 4.0, bias: float = 0.15, fizz_hz: float = 7000.0, bass_db: float = 2.0,
                 mid_hz: float = 650.0, mid_db: float = -2.0, presence_hz: float = 2800.0,
                 presence_db: float = 4.0, oversample: int = 4) -> np.ndarray:
    """High-gain guitar amp: a mid-hump booster in front (cuts the lows before the clipping, so
    chords stay tight), two asymmetric tanh gain stages with a low-pass between them, then a
    tone stack (bass, mid, presence). The clipping runs oversampled (less aliasing fizz); the
    output RMS is matched to the input, so the gain changes the colour, not the loudness."""
    rms_in = np.sqrt(np.mean(x ** 2)) + 1e-12
    y = highpass(x, sr, 0.35 * tight_hz, order=1)
    y = peaking(y, sr, tight_hz, tight_db, 0.7)
    y = y / (np.max(np.abs(y)) + 1e-12)
    os_sr = sr * oversample
    y = resample_poly(y, oversample, 1, axis=0)
    y = np.tanh(gain1 * y + bias) - np.tanh(bias)
    y = sosfilt(butter(1, fizz_hz, "low", fs=os_sr, output="sos"), y, axis=0)
    y = highpass(y, os_sr, 40.0, order=1)
    y = np.tanh(gain2 * y + 0.5 * bias) - np.tanh(0.5 * bias)
    y = resample_poly(y, 1, oversample, axis=0)[: len(x)]
    y = highpass(y, sr, 25.0)
    y = peaking(y, sr, 120.0, bass_db, 0.8)
    y = peaking(y, sr, mid_hz, mid_db, 0.8)
    y = peaking(y, sr, presence_hz, presence_db, 1.0)
    return y * rms_in / (np.sqrt(np.mean(y ** 2)) + 1e-12)


def layer_fx(x: np.ndarray, sr: int, fx: dict | None, *, loop_len: float | None = None) -> np.ndarray:
    """Per-layer processing from the preset: amp, highgainAmp, cabinet, highpass, lowpass,
    ensemble, chorus (in that order)."""
    if not fx:
        return x
    if fx.get("amp"):
        x = amp(x, sr, **fx["amp"])
    if fx.get("highgainAmp"):
        x = highgain_amp(x, sr, **fx["highgainAmp"])
    if fx.get("cabinet"):
        x = cabinet(x, sr, **fx["cabinet"])
    if fx.get("highpassHz"):
        x = highpass(x, sr, fx["highpassHz"])
    if fx.get("lowpassHz"):
        x = sosfilt(butter(2, fx["lowpassHz"], "low", fs=sr, output="sos"), x, axis=0)
    if fx.get("ensemble"):
        x = ensemble(x, sr, loop_len=loop_len, **fx["ensemble"])
    if fx.get("chorus"):
        x = chorus(x, sr, loop_len=loop_len, **fx["chorus"])
    return x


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
