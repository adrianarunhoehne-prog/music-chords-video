"""analog_pop sound: poly synth, string machine, analog bass and the chorus/ensemble effects."""
import numpy as np

from lbe.audio import effects, synth

SR = 48000


def test_poly_synth_is_deterministic_click_free_and_finite():
    a = synth.poly_synth(64, SR // 2, SR, 84, {"airLevel": 0.25})
    b = synth.poly_synth(64, SR // 2, SR, 84, {"airLevel": 0.25})
    assert np.array_equal(a, b) and np.isfinite(a).all()
    assert abs(a[0]).max() < 1e-3 and abs(a[-1]).max() < 1e-3      # starts and ends at silence
    assert 0.002 < float(np.argmax(np.abs(a[:, 0]) > 0.5 * np.abs(a[:, 0]).max())) / SR < 0.06   # defined attack


def test_analog_bass_sub_octave_adds_energy_an_octave_down():
    p = {"subOctave": 0.7, "sawLevel": 0.0, "presence": 0.0}
    x = synth.analog_bass(40, SR, SR, 96, p)[:, 0]                  # E2 = 82.4 Hz
    spec = np.abs(np.fft.rfft(x))
    f = np.fft.rfftfreq(len(x), 1 / SR)
    at = lambda hz: spec[np.argmin(np.abs(f - hz))]
    assert at(41.2) > 0.3 * at(82.4)


def test_lfo_rates_fit_the_loop_and_chorus_stays_mono_compatible():
    L = 64.962406
    r = effects._loop_rate(0.5, L)
    assert abs(r * L - round(r * L)) < 1e-9
    t = np.arange(SR * 2) / SR
    x = np.stack([np.sin(2 * np.pi * 440 * t)] * 2, axis=1)
    y = effects.chorus(x, SR, mix=0.55, depth_ms=2.2, loop_len=L)
    assert np.corrcoef(y[:, 0], y[:, 1])[0, 1] > 0.3
    z = effects.ensemble(x, SR, loop_len=L)
    assert np.isfinite(z).all() and z.shape == x.shape


def test_string_machine_swells_slowly():
    s = synth.string_machine(64, SR, SR, 84, {"attack": 0.35})[:, 0]
    early, later = np.abs(s[: int(0.05 * SR)]).max(), np.abs(s[int(0.4 * SR): int(0.6 * SR)]).max()
    assert early < 0.3 * later
