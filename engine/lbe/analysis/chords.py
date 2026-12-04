"""Chord recognition: harmonic CQT chroma + bass chroma, template scoring, HMM smoothing.

Method (own implementation, documented so results are reproducible):
1. HPSS harmonic component -> CQT chroma (treble, C3..) and bass chroma (C1..B2).
2. Frames aggregated per half-beat (beat-synchronous) or per fixed hop.
3. Each (root, quality) template is scored by cosine similarity with the log-compressed,
   normalised treble chroma, minus a complexity prior (extended chords must earn it).
4. Viterbi smoothing (librosa.sequence.viterbi) with a self-transition probability.
5. Bass note per segment from bass chroma -> inversion / slash chord (see bass.py).

Scores are heuristic similarities, not probabilities.
"""
from __future__ import annotations

import numpy as np
import librosa

from ..theory import QUALITY_BY_KEY, make_chord
from ..theory.chords import INTERVALS

ROOT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
DEFAULT_VOCAB = ["maj", "min", "dom7", "maj7", "min7", "hdim7", "dim", "aug", "sus2", "sus4",
                 "dom7sus4", "maj6", "min6", "add9", "min9", "dom9", "maj9"]
ROLE_WEIGHT = {"root": 1.0, "third": 1.0, "fifth": 0.75, "seventh": 0.8, "sixth": 0.75, "sus2": 0.9,
               "sus4": 0.9, "ninth": 0.6, "eleventh": 0.55, "thirteenth": 0.55}
BASS_WEIGHT = 0.12
LOG_GAMMA = 10.0    # log compression of chroma (benchmark: 10 beat 3, see docs/benchmarks)
BASS_IN_CHROMA = 0.0  # (0.5 tested: worse on benchmark) bass chroma blended into the template-matching chroma (roots are often only in the bass)
RELABEL_SKIP = 0.3  # ignore the first 30% of a segment when relabelling (reverb/bleed of the previous chord)
COMPLEXITY_PRIOR = {3: 0.0, 4: 0.06, 5: 0.10, 6: 0.14}


def templates(vocab: list[str] = DEFAULT_VOCAB) -> tuple[np.ndarray, list[tuple[int, str]]]:
    rows, labels = [], []
    for q in vocab:
        quality = QUALITY_BY_KEY[q]
        base = np.zeros(12)
        for iv in quality.intervals:
            role = make_chord("C", q).tone_for_pc(INTERVALS[iv][1] % 12).role
            base[INTERVALS[iv][1] % 12] = ROLE_WEIGHT.get(role, 0.6)
        for r in range(12):
            rows.append(np.roll(base, r))
            labels.append((r, q))
    T = np.array(rows)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    return T, labels


def features(y: np.ndarray, sr: int, hop: int = 2048) -> dict:
    """Harmonic chroma (treble + bass), beats and tempo for a mono signal."""
    y_h, y_p = librosa.effects.hpss(y)
    # linear magnitude CQT (a dB scale flattens chroma and biases towards dense templates)
    C = np.abs(librosa.cqt(y_h, sr=sr, hop_length=hop, fmin=librosa.note_to_hz("C1"),
                           n_bins=84, bins_per_octave=12))
    bass = C[:24]          # C1..B2
    treble = C[24:]        # C3..B7
    chroma_bass = np.array([bass[i::12].sum(axis=0) for i in range(12)])
    chroma_treble = np.array([treble[i::12].sum(axis=0) for i in range(12)])
    tempo, beats = librosa.beat.beat_track(y=y_p if np.abs(y_p).max() > 1e-4 else y, sr=sr, hop_length=hop, units="frames")
    times = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop)
    return {"chromaTreble": chroma_treble, "chromaBass": chroma_bass, "frameTimes": times,
            "beats": beats, "tempo": float(np.atleast_1d(tempo)[0]), "hop": hop, "sr": sr,
            "rms": librosa.feature.rms(y=y, hop_length=hop)[0], "yPercussive": y_p}


def _norm(x: np.ndarray) -> np.ndarray:
    x = x / np.maximum(x.max(axis=0, keepdims=True), 1e-9)
    x = np.log1p(LOG_GAMMA * x)
    n = np.linalg.norm(x, axis=0, keepdims=True)
    return x / np.maximum(n, 1e-9)


def grid(feat: dict, subdiv: int = 2, fixed_hop_sec: float | None = None) -> np.ndarray:
    """Frame boundaries for aggregation: half-beats if beats are usable, else fixed hop."""
    n = feat["chromaTreble"].shape[1]
    beats = feat["beats"]
    if fixed_hop_sec is None and len(beats) >= 8:
        b = np.concatenate([[0], beats, [n]])
        pts = []
        for a, c in zip(b[:-1], b[1:]):
            for k in range(subdiv):
                pts.append(int(a + (c - a) * k / subdiv))
        pts.append(n)
        return np.unique(np.array(pts))
    step = max(1, int(round((fixed_hop_sec or 0.25) * feat["sr"] / feat["hop"])))
    return np.unique(np.append(np.arange(0, n, step), n))


def recognize(feat: dict, *, vocab: list[str] = DEFAULT_VOCAB, p_stay: float = 0.9,
              temperature: float = 0.02, subdiv: int = 2, fixed_hop_sec: float | None = None) -> list[dict]:
    T, labels = templates(vocab)
    bounds = grid(feat, subdiv, fixed_hop_sec)
    ct = feat["chromaTreble"]
    cb = feat["chromaBass"]
    seg_t = np.array([np.median(ct[:, a:b], axis=1) if b > a else ct[:, a] for a, b in zip(bounds[:-1], bounds[1:])]).T
    seg_b = np.array([np.mean(cb[:, a:b], axis=1) if b > a else cb[:, a] for a, b in zip(bounds[:-1], bounds[1:])]).T
    energy = np.array([feat["rms"][a:b].mean() if b > a else 0 for a, b in zip(bounds[:-1], bounds[1:])])
    X = _norm(seg_t + BASS_IN_CHROMA * seg_b * (seg_t.sum() / max(seg_b.sum(), 1e-9)))
    S = T @ X  # (labels, segments) cosine similarity
    prior = np.array([COMPLEXITY_PRIOR.get(len(QUALITY_BY_KEY[q].intervals), 0.12) for _, q in labels])
    S = S - prior[:, None]
    # bass support: reward labels whose root matches the bass chroma (weak, inversions exist)
    B = seg_b / np.maximum(seg_b.sum(axis=0, keepdims=True), 1e-9)
    roots = np.array([r for r, _ in labels])
    S = S + BASS_WEIGHT * B[roots, :]
    # "no chord" state for silence
    silent = energy < 0.02 * (energy.max() + 1e-9)
    N_score = np.where(silent, S.max(axis=0) + 0.1, S.min(axis=0) - 0.1)
    S_all = np.vstack([S, N_score[None, :]])
    P = np.exp((S_all - S_all.max(axis=0, keepdims=True)) / temperature)
    P /= P.sum(axis=0, keepdims=True)
    n_states = P.shape[0]
    trans = np.full((n_states, n_states), (1 - p_stay) / (n_states - 1))
    np.fill_diagonal(trans, p_stay)
    path = librosa.sequence.viterbi(P, trans)
    times = feat["frameTimes"]
    hop_t = feat["hop"] / feat["sr"]
    seg_start = np.array([times[a] for a in bounds[:-1]])
    seg_end = np.array([times[b] if b < len(times) else times[-1] + hop_t for b in bounds[1:]])
    # merge consecutive identical states
    out = []
    i = 0
    while i < len(path):
        j = i
        while j + 1 < len(path) and path[j + 1] == path[i]:
            j += 1
        st = path[i]
        # second pass: re-score the merged segment on its later part only
        fa = bounds[i]
        fb = bounds[j + 1]
        fa2 = int(fa + RELABEL_SKIP * (fb - fa))
        blend = ct[:, fa2:fb] + BASS_IN_CHROMA * cb[:, fa2:fb] * (ct[:, fa2:fb].sum() / max(cb[:, fa2:fb].sum(), 1e-9))
        seg_ct = np.mean(_norm(blend), axis=1) if fb > fa2 else X[:, i]
        seg_ct = seg_ct / max(np.linalg.norm(seg_ct), 1e-9)
        bseg = cb[:, fa:fb].mean(axis=1)
        bseg = bseg / max(bseg.sum(), 1e-9)
        sc_lab = T @ seg_ct - prior + BASS_WEIGHT * bseg[roots]
        sc = np.append(sc_lab, S_all[-1, i:j + 1].mean())
        if st != n_states - 1:
            st = int(np.argmax(sc_lab))
        order = np.argsort(-sc[:-1])
        best = st
        if best == n_states - 1:
            label = None
        else:
            label = labels[best]
        alts = []
        for k in order[:6]:
            if k != best:
                r, q = labels[k]
                alts.append({"symbol": ROOT_NAMES[r] + QUALITY_BY_KEY[q].suffix, "score": round(float(sc[k]), 4)})
        best_sc = float(sc[best]) if label else None
        margin = (best_sc - alts[0]["score"]) if (label and alts) else None
        out.append({
            "start": float(seg_start[i]), "end": float(seg_end[j]),
            "rootPc": label[0] if label else None, "quality": label[1] if label else None,
            "symbol": (ROOT_NAMES[label[0]] + QUALITY_BY_KEY[label[1]].suffix) if label else "N",
            "score": round(best_sc, 4) if best_sc is not None else None,
            "margin": round(margin, 4) if margin is not None else None,
            "alternatives": alts[:4],
            "bassChroma": seg_b[:, i:j + 1].mean(axis=1).tolist(),
            "trebleChroma": seg_t[:, i:j + 1].mean(axis=1).tolist(),
        })
        i = j + 1
    # relabelling can make neighbours identical: merge them
    merged: list[dict] = []
    for seg in out:
        if merged and merged[-1]["symbol"] == seg["symbol"]:
            prev = merged[-1]
            prev["end"] = seg["end"]
        else:
            merged.append(seg)
    return merged
