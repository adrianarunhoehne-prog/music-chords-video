"""Offline synthesizers (numpy). Deterministic: the same notes always give the same samples.

Instruments
-----------
warm_pad    3 detuned PolyBLEP saws, 2-pole low-pass with a short filter opening, slow ADSR.
glass_keys  2-operator FM tone with decaying index (the "digital" signature colour).
sub_bass    sine + a little 2nd harmonic, soft saturation, low-pass; optional band-passed saw
            'presence' layer so the bass line stays audible on phone speakers (missing-fundamental
            effect: harmonics 2-8 make the ear hear the fundamental a small speaker cannot play).
"""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, sosfilt

from ..theory import midi_to_hz


def _adsr(n_hold: int, sr: int, a: float, d: float, s: float, r: float) -> np.ndarray:
    """Envelope for a note held n_hold samples, followed by an exponential-shaped release."""
    na, nd, nr = max(1, int(a * sr)), max(1, int(d * sr)), max(1, int(r * sr))
    env = np.empty(n_hold + nr, dtype=np.float64)
    # attack (raised cosine: no corner at the start -> no click)
    k = min(na, n_hold)
    env[:k] = 0.5 - 0.5 * np.cos(np.pi * np.arange(k) / na)
    pos = k
    if pos < n_hold:
        kd = min(nd, n_hold - pos)
        env[pos:pos + kd] = 1.0 - (1.0 - s) * (1 - np.exp(-5 * np.arange(kd) / nd)) / (1 - np.exp(-5))
        pos += kd
    if pos < n_hold:
        env[pos:n_hold] = env[pos - 1] if pos > 0 else s
    level = env[n_hold - 1] if n_hold > 0 else 0.0
    t = np.arange(nr) / nr
    # release: exponential decay that lands exactly on zero (cosine-tapered last 10%)
    rel = level * np.exp(-6.0 * t)
    taper = np.where(t > 0.9, 0.5 + 0.5 * np.cos(np.pi * (t - 0.9) / 0.1), 1.0)
    env[n_hold:] = rel * taper
    return env


def _polyblep_saw(freq: float, n: int, sr: int, phase0: float = 0.0) -> np.ndarray:
    dt = freq / sr
    phase = (phase0 + dt * np.arange(n)) % 1.0
    y = 2.0 * phase - 1.0
    m1 = phase < dt
    t = phase[m1] / dt
    y[m1] -= t + t - t * t - 1.0
    m2 = phase > 1.0 - dt
    t = (phase[m2] - 1.0) / dt
    y[m2] -= t * t + t + t + 1.0
    return y


def warm_pad(midi: int, n_hold: int, sr: int, velocity: int, p: dict) -> np.ndarray:
    f = midi_to_hz(midi)
    env = _adsr(n_hold, sr, p.get("attack", 0.12), p.get("decay", 1.2), p.get("sustain", 0.8), p.get("release", 1.4))
    n = len(env)
    detune = p.get("detuneCents", 7.0)
    # deterministic phase offsets per pitch so voices do not phase-lock
    ph = (midi * 0.6180339887) % 1.0
    left = _polyblep_saw(f * 2 ** (-detune / 1200), n, sr, ph) * 0.6 + _polyblep_saw(f, n, sr, ph + 0.33) * 0.4
    right = _polyblep_saw(f * 2 ** (detune / 1200), n, sr, ph + 0.5) * 0.6 + _polyblep_saw(f, n, sr, ph + 0.33) * 0.4
    vel = velocity / 127.0
    cutoff = min(p.get("cutoffHz", 1900.0) * (0.75 + 0.5 * vel) * (1 + 0.15 * (midi - 60) / 24), sr * 0.45)
    low = min(cutoff * 0.45, sr * 0.45)
    sos_hi = butter(2, cutoff, "low", fs=sr, output="sos")
    sos_lo = butter(2, low, "low", fs=sr, output="sos")
    open_t = int(p.get("filterOpen", 0.35) * sr)
    blend = np.ones(n)
    k = min(open_t, n)
    blend[:k] = np.linspace(0.0, 1.0, k) ** 0.7
    out = []
    for sig in (left, right):
        hi = sosfilt(sos_hi, sig)
        lo = sosfilt(sos_lo, sig)
        out.append((lo * (1 - blend) + hi * blend) * env * vel)
    return np.stack(out, axis=1) * 0.22


def glass_keys(midi: int, n_hold: int, sr: int, velocity: int, p: dict) -> np.ndarray:
    f = midi_to_hz(midi)
    env = _adsr(n_hold, sr, p.get("attack", 0.006), p.get("decay", 1.6), p.get("sustain", 0.25), p.get("release", 0.9))
    n = len(env)
    t = np.arange(n) / sr
    index = p.get("fmIndex", 2.2) * np.exp(-t / p.get("indexDecay", 0.45))
    mod = np.sin(2 * np.pi * f * p.get("ratio", 2.0) * t)
    car = np.sin(2 * np.pi * f * t + index * mod)
    vel = velocity / 127.0
    sig = car * env * vel * 0.25
    # tiny stereo offset (0.4 ms) for width; mono-compatible
    d = int(0.0004 * sr)
    right = np.concatenate([np.zeros(d), sig[:-d]]) if d else sig
    return np.stack([sig, right], axis=1)


def sub_bass(midi: int, n_hold: int, sr: int, velocity: int, p: dict) -> np.ndarray:
    f = midi_to_hz(midi)
    env = _adsr(n_hold, sr, p.get("attack", 0.008), p.get("decay", 0.6), p.get("sustain", 0.75), p.get("release", 0.25))
    n = len(env)
    t = np.arange(n) / sr
    sig = np.sin(2 * np.pi * f * t) + p.get("harmonic2", 0.18) * np.sin(4 * np.pi * f * t) \
        + p.get("harmonic3", 0.06) * np.sin(6 * np.pi * f * t)
    sig = np.tanh(sig * p.get("drive", 1.3)) / np.tanh(p.get("drive", 1.3))
    sos = butter(2, p.get("cutoffHz", 420.0), "low", fs=sr, output="sos")
    sig = sosfilt(sos, sig)
    presence = p.get("presence", 0.0)
    if presence > 0:
        saw = _polyblep_saw(f, n, sr)
        band = sosfilt(butter(2, [p.get("presenceLowHz", 180.0), p.get("presenceHighHz", 1100.0)], "band", fs=sr, output="sos"), saw)
        sig = sig + presence * band
    sig = sig * env * (velocity / 127.0) * 0.5
    return np.stack([sig, sig], axis=1)


SYNTHS = {"warm_pad": warm_pad, "glass_keys": glass_keys, "sub_bass": sub_bass}


def render_notes(notes: list[dict], synth: str, params: dict, sr: int, total_samples: int,
                 pan: dict[str, float] | None = None) -> np.ndarray:
    """Render note events (seconds) with one synth into a stereo buffer of total_samples.

    Sample positions are round(t * sr): the same rule the video uses for frames
    (round(t * fps) / ceil for display), so audio and animation share one timeline.
    """
    fn = SYNTHS[synth]
    out = np.zeros((total_samples, 2))
    pan = pan or {}
    for nt in notes:
        s0 = int(round(nt["start"] * sr))
        s1 = int(round(nt["end"] * sr))
        if s1 <= s0 or s0 >= total_samples:
            continue
        buf = fn(nt["midi"], s1 - s0, sr, nt.get("velocity", 90), params)
        pv = pan.get(nt.get("voiceId", ""), 0.0)
        gl, gr = np.cos((pv + 1) * np.pi / 4), np.sin((pv + 1) * np.pi / 4)
        buf = buf * np.array([gl, gr]) * np.sqrt(2)
        end = min(total_samples, s0 + len(buf))
        out[s0:end] += buf[: end - s0]
    return out
