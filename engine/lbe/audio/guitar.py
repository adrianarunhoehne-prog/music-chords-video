"""Electric guitar: a plucked-string model plus a strumming pattern (numpy, deterministic).

String  extended Karplus-Strong: a noise burst (pick brightness + pick-position comb) circulates
        in a delay line of one period; the loop filter (2-tap brightness filter convolved with a
        linear-interpolation fractional delay, all FIR) sets tuning and the per-period loss sets
        the decay time (shorter for higher strings). The loop is computed one period at a time
        (vectorised), which is exact because the FIR loop filter only looks back >= 1 period.
        A magnetic-pickup comb (output tapped at a fraction of the string) gives the hollow
        electric-guitar colour. When the note is released the string is damped (short fade).
Pattern Chords from music.json are strummed, not held: a full downstroke on every chord or note
        change, then eighth-note strokes on the grid (downstrokes on the beat, lighter
        upstrokes on the off-beat over the top strings), each stroke damping the previous one.
        Same notes and chord times as the visualization; only the articulation is added.
        Rock option (upStrokes false, muteOffbeats true): downstrokes only, full chord, the
        off-beat strokes palm-muted (shorter, darker strings via the layer's muteParams).
        Strum spread and humanising only delay a stroke (never early, timing contract §21).
Amp and cabinet are layer effects (effects.amp / effects.cabinet), applied to the summed chord so
the drive intermodulates like a real amp.

A generic physical model, not a sample or a model of a specific instrument or amplifier.
"""
from __future__ import annotations

import zlib

import numpy as np
from scipy.signal import lfilter

from ..theory import midi_to_hz


def _noise(seed: int, n: int) -> np.ndarray:
    return np.random.default_rng(seed).uniform(-1.0, 1.0, n)


def electric_guitar(midi: int, n_hold: int, sr: int, velocity: int, p: dict) -> np.ndarray:
    """One string pluck held n_hold samples (then damped). Returns a mono float array."""
    f0 = float(midi_to_hz(midi))
    period = sr / f0
    s = float(p.get("loopBrightness", 0.42))          # 0.5 = darkest 2-tap average, smaller = brighter
    n_loop = int(np.floor(period - s))
    frac = period - s - n_loop
    h = np.convolve([1.0 - s, s], [1.0 - frac, frac])  # 3 taps at delays n_loop, n_loop+1, n_loop+2
    # decay: T60 of the low E string, shorter for higher strings
    t60 = float(p.get("decay", 4.0)) * (82.4 / f0) ** float(p.get("decayTilt", 0.45))
    g = 10 ** (-3.0 / (t60 * f0))
    damp_n = int(float(p.get("damp", 0.035)) * sr)
    n = n_hold + damp_n
    vel = velocity / 127.0
    # excitation: one period of noise, low-passed by pick hardness (velocity opens it), pick comb
    seed = zlib.crc32(f"{midi}:{n_hold}:{velocity}:{p.get('seed', 0)}".encode())
    exc = _noise(seed, n_loop + 2)
    a = float(p.get("pickBrightness", 0.55)) * (0.55 + 0.45 * vel)
    for _ in range(2):                                   # 2 one-pole low-pass passes = softer pick
        exc = lfilter([a], [1.0, -(1.0 - a)], exc)
    k_pick = max(1, int(round(float(p.get("pickPosition", 0.18)) * period)))
    exc = exc - np.concatenate([np.zeros(k_pick), exc[:-k_pick]])
    exc -= exc.mean()
    exc /= np.max(np.abs(exc)) + 1e-12
    # string loop, one period at a time
    pad = n_loop + 2
    y = np.zeros(n + pad)
    y[pad:pad + len(exc)] = exc[: max(0, min(len(exc), n))]
    i = pad
    end = n + pad
    while i < end:
        j = min(i + n_loop, end)
        m = j - i
        fb = h[0] * y[i - n_loop:i - n_loop + m] + h[1] * y[i - n_loop - 1:i - n_loop - 1 + m] \
            + h[2] * y[i - n_loop - 2:i - n_loop - 2 + m]
        y[i:j] += g * fb
        i = j
    y = y[pad:]
    # magnetic pickup: output tapped at a fraction of the string length (comb)
    k_pu = max(1, int(round(float(p.get("pickupPosition", 0.24)) * period)))
    mix = float(p.get("pickupComb", 0.6))
    y = y - mix * np.concatenate([np.zeros(k_pu), y[:-k_pu]])
    # damping when released (hand or the next stroke), raised-cosine to zero
    if damp_n:
        y[n_hold:] *= 0.5 + 0.5 * np.cos(np.linspace(0.0, np.pi, damp_n))
    k = min(len(y), int(0.002 * sr))                     # 2 ms onset ramp: no click
    y[:k] *= np.linspace(0.0, 1.0, k)
    return y * (0.35 + 0.65 * vel) * float(p.get("level", 0.5))


def strum(notes: list[dict], *, bpm: float, offset: float, duration: float, p: dict) -> list[dict]:
    """Note events (held chords) -> stroke events. Each stroke plays the notes sounding at its
    time, spread over `strumMs` (low->high for a downstroke, high->low for an upstroke)."""
    beat = 60.0 / bpm
    grid = float(p.get("gridBeats", 0.5)) * beat
    strum_s = float(p.get("strumMs", 9.0)) / 1000.0
    jitter = float(p.get("jitterMs", 3.0)) / 1000.0
    up_strings = int(p.get("upStrings", 3))
    upstrokes = bool(p.get("upStrokes", True))        # False: every stroke is a downstroke (rock)
    mute_off = bool(p.get("muteOffbeats", False))     # palm-muted off-beat strokes (rendered with muteParams)
    acc_change, acc_beat, acc_off = (float(p.get("accentChange", 1.0)), float(p.get("accentBeat", 0.85)),
                                     float(p.get("accentOffbeat", 0.6)))
    min_gap = float(p.get("minGapBeats", 0.3)) * beat
    rng = np.random.default_rng(int(p.get("seed", 0)))
    changes = sorted({round(n["start"], 6) for n in notes})
    strokes = [(t, "change") for t in changes]
    k0 = int(np.ceil((0.0 - offset) / grid - 1e-9))
    t = offset + k0 * grid
    while t < duration - 1e-6:
        if all(abs(t - c) >= min_gap for c in changes) and t >= 0:
            on_beat = abs(((t - offset) / beat) - round((t - offset) / beat)) < 1e-6
            strokes.append((round(t, 6), "beat" if on_beat else "off"))
        t += grid
    strokes.sort()
    plan = []                                   # (time, kind, struck notes)
    for t, kind in strokes:
        sounding = sorted((n for n in notes if n["start"] <= t + 1e-6 and n["end"] > t + 1e-6), key=lambda n: n["midi"])
        if sounding:
            plan.append((t, kind, sounding[-up_strings:][::-1] if kind == "off" and upstrokes else sounding))
    out = []
    for i, (t, kind, struck) in enumerate(plan):
        acc = acc_off if kind == "off" else (acc_change if kind == "change" else acc_beat)
        lag = float(rng.uniform(0.0, jitter))
        for k, n in enumerate(struck):
            # a string rings until it is struck again (strings an upstroke misses keep ringing)
            # or its chord note ends
            t_next = next((t2 for t2, _, st2 in plan[i + 1:] if any(x is n for x in st2)), duration)
            stop = min(t_next, n["end"], duration)
            st = t + lag + k * strum_s * (1.0 + 0.15 * float(rng.uniform(-1, 1)))
            if st >= stop - 0.01:
                continue
            vel = int(np.clip(round(n.get("velocity", 90) * acc * (1 + 0.06 * float(rng.uniform(-1, 1)))), 1, 127))
            out.append({**n, "start": round(st, 6), "end": round(stop, 6), "velocity": vel,
                        "tiedFromPrevious": False, "stroke": "up" if kind == "off" and upstrokes else "down",
                        **({"palmMute": True} if kind == "off" and mute_off else {})})
    return out
