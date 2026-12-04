"""Voice-leading analysis and reconstruction.

Two separate jobs, kept separate on purpose:

1. ``reconstruct`` builds a *Reconstructed Voicing* for chord symbols: a globally
   optimal (Viterbi) path through candidate voicings that minimises movement, keeps
   common tones, avoids muddy low intervals and bad doublings. A minimal-movement
   reconstruction is NOT the voice leading of the original recording; callers must
   label it ``reconstructed_voicing``.
2. ``assign_voice_ids`` connects any sequence of voicings (transcribed, fixed or
   reconstructed, with varying sizes) into voices with stable IDs using minimum-cost
   matching, so lines can enter, exit and cross.

Pitches are MIDI numbers. The bass is its own voice ("bass").
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linear_sum_assignment

from ..theory import Chord

ROLE_PRIORITY = ["third", "sus4", "sus2", "seventh", "sixth", "ninth", "eleventh", "thirteenth", "root", "fifth"]
DOUBLING_PENALTY = {"root": 0.4, "fifth": 0.8, "third": 2.5, "sus2": 2.0, "sus4": 2.0, "sixth": 2.5,
                    "seventh": 4.0, "ninth": 3.0, "eleventh": 3.0, "thirteenth": 3.0}


@dataclass
class VLConfig:
    upper_voices: int = 4
    upper_low: int = 52      # E3
    upper_high: int = 79     # G5
    bass_low: int = 31       # G1
    bass_high: int = 50      # D3
    bass_center: float = 40  # E2
    center: float = 65.0     # F4: register centre of the upper voices
    max_adjacent_gap: int = 12
    max_span: int = 24
    w_move: float = 1.0
    w_leap: float = 0.6
    leap_threshold: int = 4
    w_common_hold: float = 0.9
    w_parallel: float = 1.0
    w_register: float = 0.25
    w_mud: float = 1.5
    omit_root_if_in_bass: bool = True


@dataclass
class Voicing:
    bass: int
    upper: list[int]                     # sorted ascending
    source: str = "reconstructed_voicing"  # or transcribed_notes / fixed

    @property
    def all(self) -> list[int]:
        return [self.bass] + list(self.upper)


@dataclass
class ChordInput:
    chord: Chord
    fixed_bass: int | None = None
    fixed_upper: list[int] | None = None   # transcribed or authored voicing; preferred
    fixed_source: str = "transcribed_notes"


def _essential_roles(chord: Chord, n: int, bass_is_root: bool, cfg: VLConfig) -> list[int]:
    tones = list(chord.tones)
    req = [t for t in tones if t.interval not in chord.quality.optional]
    if cfg.omit_root_if_in_bass and bass_is_root and len(tones) >= 4:
        req = [t for t in req if t.role != "root"]
    req.sort(key=lambda t: ROLE_PRIORITY.index(t.role) if t.role in ROLE_PRIORITY else 99)
    return [t.pc for t in req[:n]]


def bass_line(inputs: list[ChordInput], cfg: VLConfig) -> list[int]:
    """Choose an octave for each bass note (DP: small movement, near bass_center)."""
    cands = []
    for ci in inputs:
        if ci.fixed_bass is not None:
            cands.append([ci.fixed_bass])
        else:
            pc = ci.chord.bass_pc
            cands.append([m for m in range(cfg.bass_low, cfg.bass_high + 1) if m % 12 == pc])
    cost = [np.array([0.15 * abs(m - cfg.bass_center) for m in cands[0]])]
    back = []
    for k in range(1, len(cands)):
        prev = np.array(cands[k - 1])[:, None]
        cur = np.array(cands[k])[None, :]
        trans = cost[-1][:, None] + np.abs(cur - prev) + np.where(np.abs(cur - prev) > 7, 1.5, 0.0)
        idx = trans.argmin(axis=0)
        back.append(idx)
        cost.append(trans.min(axis=0) + 0.15 * np.abs(np.array(cands[k]) - cfg.bass_center))
    path = [int(cost[-1].argmin())]
    for idx in reversed(back):
        path.append(int(idx[path[-1]]))
    path.reverse()
    return [cands[k][i] for k, i in enumerate(path)]


def candidate_voicings(chord: Chord, bass: int, cfg: VLConfig) -> tuple[np.ndarray, np.ndarray]:
    """All upper-voice voicings for a chord plus their static (context-free) cost."""
    n = cfg.upper_voices
    pcs = set(chord.pitch_classes)
    pool = [m for m in range(cfg.upper_low, cfg.upper_high + 1) if m % 12 in pcs and m > bass]
    bass_is_root = chord.bass_pc == chord.root.pc
    essential = set(_essential_roles(chord, n, bass_is_root, cfg))
    role_of = {t.pc: t.role for t in chord.tones}
    has_ext = any(t.role in ("ninth", "eleventh", "thirteenth", "sus2") for t in chord.tones)
    has_b9 = any(t.interval == "b9" for t in chord.tones)
    rows, costs = [], []
    for combo in itertools.combinations(pool, n):
        gaps = np.diff(combo)
        if len(gaps) and (gaps.max() > cfg.max_adjacent_gap):
            continue
        if combo[-1] - combo[0] > cfg.max_span:
            continue
        present = [m % 12 for m in combo]
        if not essential <= set(present):
            continue
        c = cfg.w_register * abs(float(np.mean(combo)) - cfg.center)
        counts: dict[int, int] = {}
        for p in present:
            counts[p] = counts.get(p, 0) + 1
        for p, k in counts.items():
            if k > 1:
                c += DOUBLING_PENALTY.get(role_of[p], 2.0) * (k - 1)
        # tones of the chord (other than a root already in the bass) left out
        for t in chord.tones:
            if t.pc not in counts and not (t.role == "root" and bass_is_root):
                c += 0.6
        # low-interval limit: close intervals in a low register sound muddy
        if combo[0] - bass < 7 and combo[0] < 55:
            c += cfg.w_mud
        for a, b in zip(combo, combo[1:]):
            if b - a <= 2 and a < 55:
                c += cfg.w_mud
            elif b - a == 1 and not has_ext:
                c += 0.4
        # minor-ninth intervals (e.g. B3 under C5 in Cmaj7) are harsh unless the chord has a b9
        if not has_b9:
            allv = (bass,) + combo
            for i in range(len(allv)):
                for j in range(i + 1, len(allv)):
                    if allv[j] - allv[i] in (13, 25):
                        c += 1.5
        rows.append(combo)
        costs.append(c)
    if not rows:
        raise ValueError(f"no voicing candidates for {chord.symbol} above bass {bass}; widen the range")
    return np.array(rows, dtype=int), np.array(costs)


def _transition(prev: np.ndarray, cur: np.ndarray, prev_bass: int, cur_bass: int,
                common: set[int], cfg: VLConfig) -> np.ndarray:
    """Cost matrix (len(prev), len(cur)) for moving between sorted voicings."""
    d = cur[None, :, :] - prev[:, None, :]
    ad = np.abs(d)
    cost = cfg.w_move * ad.sum(-1)
    cost += cfg.w_leap * np.clip(ad - cfg.leap_threshold, 0, None).sum(-1)
    held = (ad == 0) & np.isin(prev[:, None, :] % 12, list(common))
    cost -= cfg.w_common_hold * held.sum(-1)
    # extra care for the top (melodic outer) voice
    cost += 0.5 * np.clip(ad[..., -1] - 7, 0, None)
    # parallel fifths/octaves between all voice pairs, including the bass
    pa = np.concatenate([np.full(prev.shape[:1] + (1,), prev_bass), prev], axis=1)
    cu = np.concatenate([np.full(cur.shape[:1] + (1,), cur_bass), cur], axis=1)
    nv = pa.shape[1]
    for i in range(nv):
        for j in range(i + 1, nv):
            ia = (pa[:, j] - pa[:, i]) % 12
            ic = (cu[:, j] - cu[:, i]) % 12
            perfect = np.isin(ia, [0, 7])[:, None] & (ia[:, None] == ic[None, :])
            mi = cu[None, :, i] - pa[:, None, i]
            mj = cu[None, :, j] - pa[:, None, j]
            moved_same = (mi != 0) & (np.sign(mi) == np.sign(mj))
            cost += cfg.w_parallel * (perfect & moved_same)
    return cost


def reconstruct(inputs: list[ChordInput], cfg: VLConfig | None = None, *, cyclic: bool = False) -> list[Voicing]:
    """Viterbi search for the voicing sequence with the lowest total cost.

    cyclic=True treats the sequence as a loop (last chord leads back to the first):
    the progression is unrolled three times and the middle pass is returned, so the
    loop seam is voiced like any other chord change.
    """
    cfg = cfg or VLConfig()
    if not inputs:
        return []
    k = len(inputs)
    seq = inputs * 3 if cyclic else inputs
    basses = bass_line(seq, cfg)
    cand, static = [], []
    cache: dict[tuple, tuple[np.ndarray, np.ndarray]] = {}
    for ci, b in zip(seq, basses):
        if ci.fixed_upper:
            arr = np.array([sorted(ci.fixed_upper)], dtype=int)
            cand.append(arr)
            static.append(np.zeros(1))
            continue
        key = (ci.chord.symbol, b)
        if key not in cache:
            cache[key] = candidate_voicings(ci.chord, b, cfg)
        cand.append(cache[key][0])
        static.append(cache[key][1])
    # fixed voicings may have a different size: transitions to them use matching cost
    total = [static[0].copy()]
    back = []
    for t in range(1, len(seq)):
        common = set(seq[t - 1].chord.pitch_classes) & set(seq[t].chord.pitch_classes)
        if cand[t - 1].shape[1] == cand[t].shape[1]:
            trans = _transition(cand[t - 1], cand[t], basses[t - 1], basses[t], common, cfg)
        else:
            trans = np.array([[_matching_cost(list(a), list(b)) for b in cand[t]] for a in cand[t - 1]])
        m = total[-1][:, None] + trans
        back.append(m.argmin(axis=0))
        total.append(m.min(axis=0) + static[t])
    path = [int(total[-1].argmin())]
    for idx in reversed(back):
        path.append(int(idx[path[-1]]))
    path.reverse()
    out = []
    for t, (ci, b) in enumerate(zip(seq, basses)):
        src = ci.fixed_source if ci.fixed_upper else "reconstructed_voicing"
        out.append(Voicing(b, [int(x) for x in cand[t][path[t]]], src))
    return out[k:2 * k] if cyclic else out


def _matching_cost(a: list[int], b: list[int], enter_exit: float = 6.0) -> float:
    n = max(len(a), len(b))
    m = np.full((n, n), enter_exit)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            m[i, j] = abs(x - y)
    r, c = linear_sum_assignment(m)
    return float(m[r, c].sum())


@dataclass
class VoiceAssignment:
    """Per chord: mapping voiceId -> midi (bass under 'bass')."""
    per_chord: list[dict[str, int]] = field(default_factory=list)
    voice_order: list[str] = field(default_factory=list)


def assign_voice_ids(voicings: list[Voicing], *, max_jump: int = 12, cyclic: bool = False) -> VoiceAssignment:
    """Connect voicings into voices with stable IDs.

    Equal-size sorted voicings map by rank (v1 = lowest upper voice). When sizes differ or
    notes would jump more than ``max_jump``, minimum-cost matching decides which voice
    continues, which voice ends (fade out) and which voice enters (new ID, fade in).
    """
    res = VoiceAssignment()
    next_id = 1
    prev: dict[str, int] = {}
    for vi, v in enumerate(voicings):
        cur: dict[str, int] = {"bass": v.bass}
        prev_upper = {k: m for k, m in prev.items() if k != "bass"}
        if not prev_upper:
            for m in v.upper:
                cur[f"v{next_id}"] = m
                next_id += 1
        else:
            pids = sorted(prev_upper, key=lambda k: prev_upper[k])
            if len(pids) == len(v.upper) and all(abs(prev_upper[p] - m) <= max_jump for p, m in zip(pids, v.upper)):
                for p, m in zip(pids, v.upper):
                    cur[p] = m
            else:
                n = max(len(pids), len(v.upper))
                cost = np.full((n, n), 7.0)
                for i, p in enumerate(pids):
                    for j, m in enumerate(v.upper):
                        d = abs(prev_upper[p] - m)
                        cost[i, j] = d if d <= max_jump else 50.0
                r, c = linear_sum_assignment(cost)
                used = set()
                for i, j in zip(r, c):
                    if i < len(pids) and j < len(v.upper) and cost[i, j] < 50.0:
                        cur[pids[i]] = v.upper[j]
                        used.add(j)
                for j, m in enumerate(v.upper):
                    if j not in used:
                        cur[f"v{next_id}"] = m
                        next_id += 1
        res.per_chord.append(cur)
        prev = cur
    ids = ["bass"] + sorted({k for d in res.per_chord for k in d if k != "bass"}, key=lambda s: int(s[1:]))
    res.voice_order = ids
    return res


def annotate_movements(chords: list[Chord], assignment: VoiceAssignment, *, cyclic: bool = False) -> list[dict[str, dict]]:
    """For each chord and voice: semitone movement from the previous chord and common-tone flag."""
    out = []
    n = len(assignment.per_chord)
    for i, cur in enumerate(assignment.per_chord):
        if i == 0 and not cyclic:
            prev = {}
            prev_chord = None
        else:
            prev = assignment.per_chord[i - 1]
            prev_chord = chords[i - 1]
        common = set(prev_chord.pitch_classes) & set(chords[i].pitch_classes) if prev_chord else set()
        info = {}
        for vid, m in cur.items():
            if vid in prev:
                mv = m - prev[vid]
                info[vid] = {"movement": mv, "commonTone": mv == 0 and (m % 12) in common}
            else:
                info[vid] = {"movement": None, "commonTone": False}
        out.append(info)
    _ = n
    return out


def voice_leading_summary(chords: list[Chord], assignment: VoiceAssignment) -> list[dict]:
    """Human-checkable description of each change: common tones and moving voices."""
    rows = []
    for i in range(1, len(chords)):
        a, b = assignment.per_chord[i - 1], assignment.per_chord[i]
        held, moves = [], []
        for vid in assignment.voice_order:
            if vid in a and vid in b:
                d = b[vid] - a[vid]
                (held if d == 0 else moves).append((vid, a[vid], b[vid], d))
        rows.append({
            "from": chords[i - 1].symbol, "to": chords[i].symbol,
            "commonPitchClasses": sorted(set(chords[i - 1].pitch_classes) & set(chords[i].pitch_classes)),
            "held": [h[0] for h in held],
            "moves": [{"voice": m[0], "from": m[1], "to": m[2], "semitones": m[3]} for m in moves],
            "totalMovement": int(sum(abs(m[3]) for m in moves)),
        })
    return rows
