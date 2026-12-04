import numpy as np

from lbe.audio.effects import loudness_lufs, master, true_peak_db
from lbe.audio.qa import detect_clicks
from lbe.audio.synth import render_notes


def _tone(sr=48000, sec=4.0):
    t = np.arange(int(sr * sec)) / sr
    x = 0.2 * np.sin(2 * np.pi * 220 * t) + 0.1 * np.sin(2 * np.pi * 330 * t)
    return np.stack([x, x], axis=1)


def test_master_hits_loudness_and_true_peak():
    sr = 48000
    y, _info = master(_tone(sr), sr, target_lufs=-14.0, ceiling_db=-1.0)
    assert abs(loudness_lufs(y, sr) + 14.0) < 0.7
    assert true_peak_db(y) <= -0.9


def test_click_detector_finds_a_click_and_not_a_clean_tone():
    sr = 48000
    x = _tone(sr)
    assert detect_clicks(x, sr) == []
    x[sr * 2, :] += 0.6
    assert detect_clicks(x, sr)


def test_note_starts_are_sample_accurate():
    sr = 48000
    notes = [{"start": 0.5, "end": 1.0, "midi": 45, "velocity": 100, "voiceId": "bass"}]
    y = render_notes(notes, "sub_bass", {}, sr, int(1.5 * sr))
    s0 = round(0.5 * sr)
    env = np.abs(y).sum(axis=1)
    assert env[:s0].max() == 0.0  # nothing before the onset sample
    first = int(np.argmax(env > 1e-6))
    assert s0 <= first <= s0 + int(0.001 * sr)  # attack starts at the onset (raised cosine from 0)


def test_compressor_time_constants_are_real_time():
    from lbe.audio.effects import compress
    sr = 48000
    quiet = 0.05 * np.ones((sr, 2))
    loud = 0.8 * np.ones((sr, 2))
    y = compress(np.concatenate([quiet, loud]), sr, attack=0.02, release=0.25)
    gain = y[:, 0] / np.concatenate([quiet, loud])[:, 0]
    settled = gain[sr + int(0.5 * sr)]
    # after 5 attack time constants (100 ms) the gain is within 1 dB of its settled value
    assert abs(20 * np.log10(gain[sr + int(0.1 * sr)] / settled)) < 1.0
