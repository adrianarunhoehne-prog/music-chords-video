"""Tempo, beat grid and downbeat refinement.

librosa's beat tracker reports tempo on a coarse grid of beat lags: at hop 2048 / 44.1 kHz the
neighbouring values around 133 BPM are 129.2 and 143.6 BPM. A song at 133.0 BPM is then drawn
with bar lines that drift by about two seconds over a minute. `refine_grid` keeps the tracker's
metric level and

1. searches a fine BPM grid (0.01 BPM) within ±12 % of it by onset-envelope autocorrelation
   at many beat multiples (fine hop, 11.6 ms),
2. fits the beat phase with a comb over the onset envelope,
3. resolves the off-beat ambiguity (onsets on every eighth note fit both phases) and picks the
   downbeat from where harmonic changes concentrate: beat-synchronous chroma novelty per
   position in the bar (pop harmony changes on beat 1),
4. checks that a constant tempo is plausible: the tracker's own beats must lie on the refined
   grid (or its off-beats). Otherwise it keeps the coarse result and says so.

This is a rule-based estimate, not a downbeat model; the result states its basis.
"""
from __future__ import annotations

import numpy as np
import librosa

SEARCH = 0.12          # ± fraction around the coarse BPM (adjacent coarse bins differ by ~11 %)
BPM_STEP = 0.01
HOP = 512              # at 44.1 kHz: 11.6 ms
MAX_RESIDUAL_P90 = 0.06  # s; tracker beats must lie this close to the grid (or its off-beats)


def _onset_env(y_p: np.ndarray, sr: int, hop: int) -> tuple[np.ndarray, np.ndarray]:
    env = librosa.onset.onset_strength(y=y_p, sr=sr, hop_length=hop)
    return env, librosa.frames_to_time(np.arange(len(env)), sr=sr, hop_length=hop)


def fine_bpm(env: np.ndarray, sr: int, hop: int, coarse_bpm: float) -> float:
    e = env - env.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    idx = np.arange(len(ac))
    cands = np.arange(coarse_bpm * (1 - SEARCH), coarse_bpm * (1 + SEARCH), BPM_STEP)
    lag0 = 60.0 / cands * sr / hop                      # beat lag in frames per candidate
    kmax = int(max(4, min(32, (len(ac) - 1) / lag0.max() / 2)))
    ks = np.arange(1, kmax + 1)
    scores = np.interp(np.outer(lag0, ks), idx, ac).sum(axis=1)
    return float(cands[int(np.argmax(scores))])


def comb_phase(env: np.ndarray, t_env: np.ndarray, period: float, dur: float, step: float = 0.002) -> tuple[float, np.ndarray]:
    phases = np.arange(0, period, step)
    scores = np.array([np.interp(np.arange(p, dur, period), t_env, env).sum() for p in phases])
    return float(phases[int(np.argmax(scores))]), scores


def beat_novelty(chroma: np.ndarray, frame_times: np.ndarray, beats: np.ndarray) -> np.ndarray:
    """1 − cosine similarity of the mean chroma of each beat with the previous beat."""
    rows = []
    for a, b in zip(beats[:-1], beats[1:]):
        sel = (frame_times >= a) & (frame_times < b)
        rows.append(chroma[:, sel].mean(axis=1) if sel.any() else np.zeros(chroma.shape[0]))
    v = np.array(rows)
    v = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
    return np.r_[0.0, 1.0 - (v[1:] * v[:-1]).sum(axis=1)]


def refine_grid(y_p: np.ndarray, sr: int, coarse_bpm: float, coarse_beats: np.ndarray,
                chroma: np.ndarray, chroma_times: np.ndarray, dur: float) -> dict:
    """Refined constant-tempo grid. Returns bpm, beat phase, first downbeat, uniform beat times
    and the evidence; `refined: False` (coarse values kept) if a constant tempo does not fit."""
    env, t_env = _onset_env(y_p, sr, HOP)
    bpm = fine_bpm(env, sr, HOP, coarse_bpm)
    P = 60.0 / bpm
    phase, _ = comb_phase(env, t_env, P, dur)
    off = (phase + P / 2) % P
    onset_ratio = float(np.interp(np.arange(off, dur, P), t_env, env).sum()
                        / max(np.interp(np.arange(phase, dur, P), t_env, env).sum(), 1e-9))
    best = None
    for ph in (phase, off):
        beats = np.arange(ph, dur + P, P)
        nov = beat_novelty(chroma, chroma_times, beats)[:-1] if len(beats) > 8 else np.zeros(1)
        pos = np.arange(len(nov)) % 4
        means = [float(nov[pos == j].mean()) if (pos == j).any() else 0.0 for j in range(4)]
        j = int(np.argmax(means))
        others = np.mean([m for i, m in enumerate(means) if i != j]) or 1e-9
        contrast = means[j] / others
        # onset evidence for the off-beat phase must not be much weaker
        ok = ph == phase or onset_ratio >= 0.7
        if ok and (best is None or contrast > best["contrast"]):
            best = {"phase": ph, "pos": j, "contrast": contrast, "means": means}
    downbeat = (best["phase"] + best["pos"] * P) % (4 * P)
    grid = np.arange(best["phase"], dur, P)
    # constant tempo check against the tracker's own beats (mod half a beat: off-beat confusion)
    cb = np.asarray(coarse_beats, dtype=float)
    half = P / 2
    res = np.abs(((cb - best["phase"] + half / 2) % half) - half / 2) if len(cb) else np.array([0.0])
    p90 = float(np.percentile(res, 90))
    refined = p90 <= MAX_RESIDUAL_P90
    level = "medium" if refined and best["contrast"] >= 1.5 else "low"
    out = {
        "refined": refined, "bpm": round(bpm, 2) if refined else round(coarse_bpm, 2),
        "coarseBpm": round(coarse_bpm, 2), "beatPhaseSec": round(best["phase"], 4),
        "downbeatSec": round(downbeat, 4) if refined else None,
        "beatTimes": [round(float(t), 4) for t in grid] if refined else [round(float(t), 4) for t in cb],
        "evidence": {"trackerBeatResidualP90Sec": round(p90, 4), "offbeatOnsetRatio": round(onset_ratio, 3),
                     "chordChangeNoveltyByBeatInBar": [round(m, 4) for m in best["means"]],
                     "downbeatContrast": round(best["contrast"], 2)},
        "level": level,
    }
    if refined:
        out["method"] = ("librosa.beat.beat_track (coarse) refined: onset autocorrelation on a 0.01 BPM grid, "
                         "comb-fitted beat phase, downbeat = beat position where harmonic changes concentrate")
        out["note"] = ("constant tempo assumed (the tracker's beats lie on the grid, 90th-percentile residual "
                       f"{p90 * 1000:.0f} ms); downbeat contrast {best['contrast']:.2f} – a rule-based estimate, "
                       "not a downbeat model; check bar 1 against the song")
    else:
        out["method"] = "librosa.beat.beat_track on percussive component (refinement rejected)"
        out["note"] = (f"bpm is on a coarse grid and can be off by x2 or x0.5; a constant-tempo grid did not fit "
                       f"the tracker's beats (90th-percentile residual {p90 * 1000:.0f} ms): tempo may vary; "
                       "bar lines assume the first detected beat is a downbeat")
    return out
