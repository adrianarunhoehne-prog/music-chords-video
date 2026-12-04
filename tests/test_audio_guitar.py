"""Electric guitar model, strumming and original-layer placement."""
import numpy as np

from lbe.audio.guitar import electric_guitar, strum
from lbe.audio.overlay import _place

SR = 48000
P = {"decay": 5.0, "decayTilt": 0.35, "loopBrightness": 0.36, "pickBrightness": 0.5, "pickPosition": 0.18,
     "pickupPosition": 0.22, "pickupComb": 0.55, "damp": 0.03, "level": 0.5}


def test_string_is_in_tune_deterministic_and_damped():
    import librosa
    for midi in (40, 57, 71):
        y = electric_guitar(midi, SR, SR, 100, P)
        f0 = float(np.median(librosa.yin(y[2000:SR // 2], fmin=60, fmax=1200, sr=SR)))
        ref = 440 * 2 ** ((midi - 69) / 12)
        assert abs(1200 * np.log2(f0 / ref)) < 3.0
        assert np.array_equal(y, electric_guitar(midi, SR, SR, 100, P))
        assert len(y) == SR + int(0.03 * SR) and abs(y[-1]) < 1e-9   # damped to zero after release


def test_strum_upstroke_misses_low_strings_which_keep_ringing():
    bpm = 120.0                                    # beat 0.5 s, eighth 0.25 s
    notes = [{"voiceId": f"v{i}", "midi": m, "start": 0.0, "end": 2.0, "velocity": 90} for i, m in enumerate((48, 52, 55, 60))]
    pat = {"gridBeats": 0.5, "strumMs": 8, "jitterMs": 0, "upStrings": 2, "seed": 1}
    ev = strum(notes, bpm=bpm, offset=0.0, duration=2.0, p=pat)
    low = sorted((e for e in ev if e["midi"] == 48), key=lambda e: e["start"])
    top = sorted((e for e in ev if e["midi"] == 60), key=lambda e: e["start"])
    assert [round(e["start"], 3) for e in low] == [0.0, 0.5, 1.0, 1.5]          # downstrokes on the beat only
    assert low[0]["end"] == 0.5                                                  # rings through the upstroke at 0.25
    assert len(top) == 8 and top[1]["stroke"] == "up"                            # every eighth
    assert all(e["start"] >= 0.0 for e in ev)                                    # never before the data time
    up = [e for e in ev if abs(e["start"] - 0.25) < 0.02]
    assert sorted(e["midi"] for e in up) == [55, 60] and up[0]["midi"] == 60     # high -> low


def test_joined_placements_crossfade_without_a_gap():
    src = np.ones((SR * 3, 2))
    out = np.zeros((SR * 2, 2))
    _place(out, src, 0.0, 1.0, 2.0, 0.0, 1.0, SR, 480, joined=False)
    _place(out, src, 0.0, 1.0, 2.0, 1.0, 2.0, SR, 480, joined=True)
    mid = out[int(0.9 * SR):int(1.1 * SR), 0]
    assert mid.min() > 0.99 and mid.max() < 1.42                                  # equal-power joint, no dip
    assert out[0, 0] == 0.0 and out[int(0.01 * SR), 0] == 1.0                     # free start: short fade-in


def test_highgain_amp_keeps_level_and_adds_harmonics_without_aliasing():
    from lbe.audio.effects import highgain_amp
    t = np.arange(SR) / SR
    x = 0.3 * np.sin(2 * np.pi * 220 * t)
    x = np.stack([x, x], axis=1)
    y = highgain_amp(x, SR)
    assert np.all(np.isfinite(y))
    assert abs(20 * np.log10(np.sqrt(np.mean(y ** 2)) / np.sqrt(np.mean(x ** 2)))) < 0.1
    spec = np.abs(np.fft.rfft(y[:, 0] * np.hanning(SR))) ** 2
    f = np.fft.rfftfreq(SR, 1 / SR)
    harm = sum(spec[(f > k * 220 - 5) & (f < k * 220 + 5)].sum() for k in range(2, 12))
    # a clean sine has ~0 % of its energy in harmonics, a fully clipped one (square) ~19 %
    assert harm / spec.sum() > 0.08                    # clearly distorted
    # aliasing folds harmonics above Nyquist onto frequencies that are no multiple of 220 Hz
    near = np.abs(f / 220 - np.round(f / 220)) * 220 < 6
    inharmonic = spec[(~near) & (f > 100)].sum() / spec.sum()
    assert inharmonic < 1e-3                           # oversampled clipping: little aliasing


def test_double_tracked_rock_guitar_is_wide_and_mono_safe():
    from lbe.audio import _render_synth_layer
    music = {"tempo": {"bpm": 120.0, "offsetSec": 0.0}}
    notes = [{"voiceId": v, "midi": m, "start": 0.0, "end": 2.0, "velocity": 90} for v, m in (("v1", 52), ("v2", 59), ("v3", 64))]
    layer = {"id": "g", "synth": "electric_guitar", "params": P, "_raw_sel": notes,
             "pattern": {"gridBeats": 0.5, "upStrokes": False, "muteOffbeats": True, "seed": 3},
             "muteParams": {"decay": 0.35}, "doubleTrack": {"pan": 0.9, "seedOffset": 101}}
    buf = _render_synth_layer([], layer, music, {}, SR, 3 * SR, 2.0)
    corr = np.corrcoef(buf[:, 0], buf[:, 1])[0, 1]
    assert corr < 0.8                                  # two takes, not one copied
    mono = buf.mean(axis=1)
    assert np.sqrt(np.mean(mono ** 2)) > 0.5 * np.sqrt(np.mean(buf ** 2))   # no cancellation in mono
