"""Tempo refinement: a 133 BPM groove must not come out on librosa's coarse grid (129.2/136),
and bar 1 must be found from where the chords change."""
import numpy as np

from lbe.analysis import chords as chord_mod
from lbe.analysis.tempo import refine_grid
from lbe.cli import snap_to_grid

SR = 44100


def _groove(bpm=133.0, downbeat=0.3, bars=12):
    P = 60.0 / bpm
    n = int((downbeat + bars * 4 * P + 0.5) * SR)
    y = np.zeros(n)
    t = np.arange(int(0.08 * SR)) / SR
    kick = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 30)
    hat = np.random.default_rng(0).normal(size=len(t)) * np.exp(-t * 120) * 0.25
    for k in range(-1, bars * 8):              # eighth notes; kick on every beat
        i = int((downbeat + k * P / 2) * SR)
        if 0 <= i < n - len(t):
            y[i:i + len(t)] += hat + (kick if k % 2 == 0 else 0)
    chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]   # C Am F G, one per bar
    for b in range(bars):
        a, e = int((downbeat + b * 4 * P) * SR), int((downbeat + (b + 1) * 4 * P) * SR)
        tt = np.arange(e - a) / SR
        for m in chords[b % 4]:
            y[a:e] += 0.15 * np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) * np.minimum(1, tt / 0.01)
    return y, P


def test_refines_coarse_tempo_and_finds_downbeat():
    y, P = _groove()
    f = chord_mod.features(y, SR)
    import librosa
    bt = librosa.frames_to_time(f["beats"], sr=SR, hop_length=f["hop"])
    chroma = np.log1p(100 * (f["chromaTreble"] + f["chromaBass"]) / (f["chromaTreble"] + f["chromaBass"]).max())
    r = refine_grid(f["yPercussive"], SR, f["tempo"], bt, chroma, f["frameTimes"], len(y) / SR)
    assert r["refined"]
    assert abs(r["bpm"] - 133.0) < 0.1, r
    bar = 4 * P
    d = (r["downbeatSec"] - 0.3) % bar
    assert min(d, bar - d) < 0.03, r


def test_snap_to_grid_moves_boundaries_to_eighths_only():
    class S:
        def __init__(self, a, b):
            self.start, self.end = a, b
    tempo = {"refined": True, "bpm": 120.0, "beatPhaseSec": 0.1}   # eighth = 0.25 s
    segs = [S(0.0, 2.17), S(2.17, 2.2), S(2.2, 4.0)]
    rows = [{"start": s.start, "end": s.end, "symbol": x} for s, x in zip(segs, "ABC")]
    segs, rows = snap_to_grid(segs, rows, tempo, 4.0)
    assert [(s.start, s.end) for s in segs] == [(0.0, 2.1), (2.1, 4.0)]   # 0.07 s sliver collapses
    assert [r["symbol"] for r in rows] == ["A", "C"]
    unrefined = [S(0.0, 2.17)]
    assert snap_to_grid(unrefined, [], {"refined": False}, 4.0)[0][0].end == 2.17
