"""Offline synthesizers (numpy). Deterministic: the same notes always give the same samples.

Instruments
-----------
warm_pad    3 detuned PolyBLEP saws, 2-pole low-pass with a short filter opening, slow ADSR.
glass_keys  2-operator FM tone with decaying index (the "digital" signature colour).
sub_bass    sine + a little 2nd harmonic, soft saturation, low-pass; optional band-passed saw
            'presence' layer so the bass line stays audible on phone speakers (missing-fundamental
            effect: harmonics 2-8 make the ear hear the fundamental a small speaker cannot play).
poly_synth  analog-style polysynth voice: saw + pulse-width-modulated pulse, slightly detuned,
            slow deterministic pitch drift, 24 dB/oct low-pass with a fast filter envelope (a
            clearly defined but smooth attack that settles into a warm body), soft saturation.
string_machine  analog string-ensemble voice: three detuned saws, gentle low-pass, slow swell;
            meant to be run through the `ensemble` effect and kept quiet under the poly synth.
analog_bass clean deep synth bass: sine + low-passed saw with a short filter envelope for
            definition, optional sub-oscillator an octave down, little drive, mono; optional
            phone-speaker presence layer like sub_bass.

None of these imitates a specific commercial instrument; they are generic subtractive designs.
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


def _polyblep(phase: np.ndarray, dt: np.ndarray) -> np.ndarray:
    """PolyBLEP residual for a unit step at phase 0 (dt may vary per sample)."""
    y = np.zeros_like(phase)
    m1 = phase < dt
    t = phase[m1] / dt[m1]
    y[m1] = t + t - t * t - 1.0
    m2 = phase > 1.0 - dt
    t = (phase[m2] - 1.0) / dt[m2]
    y[m2] = t * t + t + t + 1.0
    return y


def _saw_var(freq: np.ndarray, sr: int, phase0: float) -> np.ndarray:
    """Band-limited saw with a per-sample frequency (pitch drift)."""
    dt = freq / sr
    phase = (phase0 + np.cumsum(dt) - dt[0]) % 1.0
    return 2.0 * phase - 1.0 - _polyblep(phase, dt)


def _pulse_var(freq: np.ndarray, sr: int, phase0: float, width: np.ndarray) -> np.ndarray:
    """Band-limited pulse (difference of two saws) with per-sample frequency and pulse width."""
    dt = freq / sr
    phase = (phase0 + np.cumsum(dt) - dt[0]) % 1.0
    ph2 = (phase + width) % 1.0
    a = 2.0 * phase - 1.0 - _polyblep(phase, dt)
    b = 2.0 * ph2 - 1.0 - _polyblep(ph2, dt)
    return (a - b) * 0.5            # mean is zero for any width: no DC offset


def _drift(midi: int, n: int, sr: int, cents: float, rate: float, seed: float) -> np.ndarray:
    """Slow deterministic pitch drift (two incommensurate sines), in cents."""
    t = np.arange(n) / sr
    ph = (midi * seed) % 1.0
    return cents * (0.7 * np.sin(2 * np.pi * (rate * t + ph)) + 0.3 * np.sin(2 * np.pi * (rate * 2.37 * t + 2 * ph)))


def _filter_env(n_hold: int, n: int, sr: int, attack: float, decay: float, sustain: float) -> np.ndarray:
    """0..1 envelope of the filter brightness: fast rise, exponential settle to `sustain`."""
    t = np.arange(n) / sr
    na = max(attack, 1e-4)
    rise = np.clip(t / na, 0, 1)
    rise = 0.5 - 0.5 * np.cos(np.pi * rise)
    settle = sustain + (1 - sustain) * np.exp(-np.maximum(t - na, 0) / max(decay, 1e-3))
    env = np.where(t < na, rise, settle)
    if n > n_hold > 0:                       # after note-off the brightness falls with the amp release
        env[n_hold:] = env[n_hold - 1] * np.linspace(1.0, 0.6, n - n_hold)
    return env


def poly_synth(midi: int, n_hold: int, sr: int, velocity: int, p: dict) -> np.ndarray:
    f = midi_to_hz(midi)
    env = _adsr(n_hold, sr, p.get("attack", 0.012), p.get("decay", 0.8), p.get("sustain", 0.85), p.get("release", 0.5))
    n = len(env)
    t = np.arange(n) / sr
    det = p.get("detuneCents", 5.0)
    drift = _drift(midi, n, sr, p.get("driftCents", 2.0), p.get("driftRate", 0.23), 0.6180339887)
    ph = (midi * 0.7548776662) % 1.0
    f1 = f * 2 ** ((drift - det) / 1200)
    f2 = f * 2 ** ((-drift * 0.8 + det) / 1200)
    pw = 0.5 + p.get("pwmDepth", 0.12) * np.sin(2 * np.pi * (p.get("pwmRate", 0.37) * t + ph))
    saw = _saw_var(f1, sr, ph)
    pulse = _pulse_var(f2, sr, (ph + 0.41) % 1.0, pw)
    vel = velocity / 127.0
    key = 2 ** (p.get("keyTrack", 0.5) * (midi - 60) / 12)
    body = min(p.get("cutoffHz", 1800.0) * key * (0.8 + 0.4 * vel), sr * 0.45)
    bright = min(body * p.get("filterEnvAmount", 2.6), sr * 0.45)
    fenv = _filter_env(n_hold, n, sr, p.get("filterAttack", 0.004), p.get("filterDecay", 0.3), 0.0)
    sos_b = butter(4, body, "low", fs=sr, output="sos")
    sos_h = butter(4, bright, "low", fs=sr, output="sos")
    drive = p.get("drive", 1.4)
    mix_a, mix_b = p.get("sawLevel", 0.55), p.get("pulseLevel", 0.45)
    air = p.get("airLevel", 0.0)        # a little of the oscillators' 4-12 kHz content: open, airy top
    sos_air = butter(2, [4000, min(12000, sr * 0.45)], "band", fs=sr, output="sos") if air > 0 else None
    out = []
    for wa, wb in ((mix_a + 0.08, mix_b - 0.08), (mix_a - 0.08, mix_b + 0.08)):   # slight L/R oscillator balance
        sig = wa * saw + wb * pulse
        lo, hi = sosfilt(sos_b, sig), sosfilt(sos_h, sig)
        y = lo + fenv * (hi - lo)
        if sos_air is not None:
            y = y + air * sosfilt(sos_air, sig)
        y = np.tanh(drive * y) / np.tanh(drive)
        out.append(y * env * vel)
    return np.stack(out, axis=1) * 0.2


def string_machine(midi: int, n_hold: int, sr: int, velocity: int, p: dict) -> np.ndarray:
    f = midi_to_hz(midi)
    env = _adsr(n_hold, sr, p.get("attack", 0.35), p.get("decay", 1.0), p.get("sustain", 1.0), p.get("release", 0.9))
    n = len(env)
    det = p.get("detuneCents", 6.0)
    drift = _drift(midi, n, sr, p.get("driftCents", 1.5), 0.17, 0.4142135623)
    ph = (midi * 0.5698402910) % 1.0
    sig = sum(_saw_var(f * 2 ** ((drift * s + c) / 1200), sr, (ph + k * 0.29) % 1.0)
              for k, (c, s) in enumerate(((-det, 1.0), (0.0, -0.6), (det, 0.4)))) / 3.0
    key = 2 ** (0.4 * (midi - 60) / 12)
    sig = sosfilt(butter(2, min(p.get("cutoffHz", 2200.0) * key, sr * 0.45), "low", fs=sr, output="sos"), sig)
    sig = sig * env * (velocity / 127.0) * 0.22
    return np.stack([sig, sig], axis=1)


def analog_bass(midi: int, n_hold: int, sr: int, velocity: int, p: dict) -> np.ndarray:
    f = midi_to_hz(midi)
    env = _adsr(n_hold, sr, p.get("attack", 0.005), p.get("decay", 0.5), p.get("sustain", 0.85), p.get("release", 0.12))
    n = len(env)
    t = np.arange(n) / sr
    sub = np.sin(2 * np.pi * f * t)
    saw = _polyblep_saw(f, n, sr, 0.25)
    fenv = _filter_env(n_hold, n, sr, 0.003, p.get("filterDecay", 0.12), 0.0)
    body, top = p.get("cutoffHz", 240.0), p.get("cutoffHz", 240.0) * p.get("filterEnvAmount", 3.0)
    lo = sosfilt(butter(4, body, "low", fs=sr, output="sos"), saw)
    hi = sosfilt(butter(4, min(top, sr * 0.45), "low", fs=sr, output="sos"), saw)
    # optional sub-oscillator one octave down (standard synth-bass design): depth without moving the
    # written bass note, which stays the clearly defined pitch through its harmonics
    sub_oct = p.get("subOctave", 0.0) * np.sin(np.pi * f * t)
    sig = p.get("subLevel", 1.0) * sub + sub_oct + p.get("sawLevel", 0.35) * (lo + fenv * (hi - lo))
    drive = p.get("drive", 1.1)
    sig = np.tanh(drive * sig) / np.tanh(drive)
    presence = p.get("presence", 0.0)
    if presence > 0:
        band = sosfilt(butter(2, [p.get("presenceLowHz", 180.0), p.get("presenceHighHz", 1100.0)], "band", fs=sr,
                              output="sos"), saw)
        sig = sig + presence * band
    sig = sig * env * (velocity / 127.0) * 0.5
    return np.stack([sig, sig], axis=1)


from .guitar import electric_guitar  # noqa: E402  (plucked-string model, see guitar.py)

SYNTHS = {"warm_pad": warm_pad, "glass_keys": glass_keys, "sub_bass": sub_bass, "poly_synth": poly_synth,
          "string_machine": string_machine, "analog_bass": analog_bass, "electric_guitar": electric_guitar}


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
        if buf.ndim == 1:
            buf = buf[:, None]
        pv = pan.get(nt.get("voiceId", ""), 0.0)
        gl, gr = np.cos((pv + 1) * np.pi / 4), np.sin((pv + 1) * np.pi / 4)
        buf = buf * np.array([gl, gr]) * np.sqrt(2)
        end = min(total_samples, s0 + len(buf))
        out[s0:end] += buf[: end - s0]
    return out
