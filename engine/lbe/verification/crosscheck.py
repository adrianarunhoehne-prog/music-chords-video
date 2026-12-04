"""Cross-check of the automatic analysis against an external chord reference (PROJECT_SPEC §10).

An external reference is a chord chart, a tutorial or a chord app, recorded from the owner's
screenshots in `analysis/crosscheck.json`. It is evidence, never the only source: each external
chord is scored against the audio of the time it covers.

* bass: the bass pitch class by two methods, CQT bass chroma (C1–B2) and pYIN on the low-passed
  harmonic part. A gliding 808 can make pYIN read a neighbouring semitone.
* third: the energy of the chord's third against the other third (major vs minor), from the
  treble chroma (C3–B5).
* tones: how many required chord tones are among the 5 strongest treble pitch classes, and
  whether extensions (7, 9 …) are among the 6 strongest.

Levels are rule-based agreement levels, not probabilities (`calibrated: false`):

* conflict: the bass pitch class is not a chord tone by both methods.
* high: root confirmed by both bass methods (or by CQT with a clear share), the third is not
  contradicted, at least 2/3 of the required tones are present, and extensions are confirmed.
* medium: the root is confirmed by at least one bass method.
* low: no root evidence (quiet bar, no bass).

Classification and status: high → detected_chord / verified; medium → detected_chord /
needs_review; low → unverified_hypothesis / needs_review; conflict → unverified_hypothesis /
conflict, with the audio's bass listed as an alternative. Bars without an external chord keep
the automatic result.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from ..arrangement import Segment, build_from_segments, segments_from_music
from ..theory import parse_chord

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
HOP = 512
SR = 22050
EVIDENCE_VERSION = 3


def audio_features(wav_path) -> dict:
    """Frame-level bass/treble chroma and bass f0 for the whole excerpt (cache this)."""
    import librosa
    import scipy.signal as ss
    y, sr = librosa.load(str(wav_path), sr=SR, mono=True)
    yh, _ = librosa.effects.hpss(y)
    # 3 bins per semitone, centre bin only: a strong note leaks far less into its neighbours
    # than with 12 bins per octave (a loud C♯ otherwise reads as C and D as well)
    C = np.abs(librosa.cqt(yh, sr=sr, hop_length=HOP, fmin=librosa.note_to_hz("C1") / 2 ** (1 / 36),
                           n_bins=72 * 3, bins_per_octave=36))[1::3]
    bass = np.array([C[:24][i::12].sum(axis=0) for i in range(12)])
    treble = np.array([C[24:60][i::12].sum(axis=0) for i in range(12)])
    b, a = ss.butter(6, 140 / (sr / 2))
    f0, voiced, _ = librosa.pyin(ss.filtfilt(b, a, yh), fmin=28, fmax=140, sr=sr, hop_length=HOP, frame_length=8192)
    midi = np.where(voiced, librosa.hz_to_midi(np.nan_to_num(f0, nan=1.0)), np.nan)
    rms = librosa.feature.rms(y=y, hop_length=HOP)[0][:C.shape[1]]
    return {"times": librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=HOP),
            "bass": bass, "treble": treble, "bassMidi": midi, "rms": rms}


def span_evidence(feat: dict, a: float, b: float) -> dict:
    t = feat["times"]
    sel = (t >= a) & (t < b)
    if sel.sum() < 3:
        return {"bassCqt": None, "bassCqtShare": 0.0, "bassF0": None, "bassF0Share": 0.0, "treble": [0.0] * 12}
    bc = feat["bass"][:, sel].mean(axis=1)
    tc = feat["treble"][:, sel].mean(axis=1)
    tc = tc / max(float(tc.max()), 1e-9)
    m = feat["bassMidi"][sel]
    m = m[~np.isnan(m)]
    f0_pc, f0_share = None, 0.0
    if len(m) >= 5:
        pcs, cnt = np.unique(np.round(m).astype(int) % 12, return_counts=True)
        f0_pc, f0_share = int(pcs[np.argmax(cnt)]), float(cnt.max() / sel.sum())
    return {"bassCqt": int(np.argmax(bc)), "bassCqtShare": round(float(bc.max() / max(bc.sum(), 1e-9)), 3),
            "bassF0": f0_pc, "bassF0Share": round(f0_share, 3), "treble": [round(float(x), 3) for x in tc]}


def score(symbol: str, ev: dict) -> dict:
    """Agreement level of one external chord with the audio evidence of its span."""
    ch = parse_chord(symbol)
    pcs = set(ch.pitch_classes)
    root = ch.pitch_classes[0]
    req = set(ch.required_pcs)
    tre = np.array(ev["treble"])
    order = [int(i) for i in np.argsort(-tre)]
    top5, top6 = set(order[:5]), set(order[:6])
    bass_votes = [p for p in (ev["bassCqt"] if ev["bassCqtShare"] >= 0.1 else None, ev["bassF0"]) if p is not None]
    root_votes = sum(1 for p in bass_votes if p == root)
    bass_conflict = len(bass_votes) == 2 and all(p not in pcs for p in bass_votes)
    third = next((t for t in ch.tones if t.role == "third"), None)
    third_ok = None
    if third is not None:
        tpc = (root + (3 if third.interval == "b3" else 4)) % 12
        other = (root + (4 if third.interval == "b3" else 3)) % 12
        third_ok = bool(tre[tpc] >= tre[other])
    coverage = len(req & top5) / max(len(req), 1)
    triad = {root, (root + 7) % 12} | ({(root + (3 if third.interval == "b3" else 4)) % 12} if third else set())
    ext = pcs - triad
    ext_ok = all(p in top6 for p in ext)
    if bass_conflict:
        level = "conflict"
    elif root_votes >= 1 and third_ok is not False and coverage >= 2 / 3 and ext_ok and \
            (root_votes == 2 or ev["bassCqtShare"] >= 0.2):
        level = "high"
    elif root_votes >= 1:
        level = "medium"
    else:
        level = "low"
    bass_names = "/".join(NAMES[p] for p in dict.fromkeys(bass_votes)) or "none"
    basis = (f"external chord {symbol}; audio bass {bass_names} (CQT {NAMES[ev['bassCqt']] if ev['bassCqt'] is not None else '–'} "
             f"share {ev['bassCqtShare']}, pYIN {NAMES[ev['bassF0']] if ev['bassF0'] is not None else '–'}); "
             f"root votes {root_votes}/2; third {'n/a' if third_ok is None else ('present' if third_ok else 'NOT confirmed')}; "
             f"chord tones in top 5: {coverage:.2f}; extensions {'confirmed' if ext_ok else 'NOT confirmed' if ext else 'none'}")
    return {"level": level, "rootVotes": root_votes, "bassConflict": bass_conflict, "thirdOk": third_ok,
            "coverage": round(coverage, 2), "extensionsOk": ext_ok if ext else None, "audioBass": bass_votes,
            "basis": basis, "topTreble": [NAMES[i] for i in order[:5]]}


def compatible(a: str, b: str) -> bool:
    """Same root and same third (E vs Emaj7 is a simplification, E vs C♯m7 a contradiction)."""
    ca, cb = parse_chord(a), parse_chord(b)
    third = lambda c: next(((c.pitch_classes[0] + (3 if t.interval == "b3" else 4)) % 12
                            for t in c.tones if t.role == "third"), None)
    return ca.pitch_classes[0] == cb.pitch_classes[0] and third(ca) == third(cb)


def external_spans(xc: dict, *, bpm: float, offset: float, dur: float) -> list[dict]:
    """crosscheck.json entries -> time spans in the excerpt (bar grid, optional beat splits)."""
    if not xc.get("entries"):
        return []                      # references only (no chord-app screenshots)
    shift = int(xc["alignment"]["appBarMinusExcerptBar"])
    bar, beat = 240.0 / bpm, 60.0 / bpm
    spans = []
    for e in xc["entries"]:
        if not e.get("chord"):
            continue
        k = int(e["appBar"]) - shift                      # excerpt bar number, 1-based
        a0 = offset + (k - 1) * bar
        parts = e.get("beats") or [{"beat": 1, "chord": e["chord"]}]
        for i, p in enumerate(parts):
            a = a0 + (p["beat"] - 1) * beat
            b = a0 + (parts[i + 1]["beat"] - 1) * beat if i + 1 < len(parts) else a0 + bar
            a, b = max(a, 0.0), min(b, dur)
            if b - a > 1e-3:
                spans.append({"reference": "app", "appBar": e["appBar"], "excerptBar": k, "beat": p["beat"],
                              "chord": p["chord"], "start": round(a, 6), "end": round(b, 6),
                              "screenshot": e.get("screenshot")})
    return spans


def reference_spans(ref: dict, decoded: dict, *, bpm: float, offset: float, dur: float) -> tuple[list[dict], list[tuple[float, float]]]:
    """A decoded beat-based reference (e.g. Hooktheory) placed from an excerpt bar on.
    `repeats` (default 1) plays the reference's chords that many times in a row, one period =
    its `lengthBeats` (a short cycle seen once, e.g. in tutorial screenshots, recorded as the
    pattern of a whole section; the basis for that belongs in crosscheck.json).
    Returns chord spans and rest spans (no chord)."""
    bar, beat = 240.0 / bpm, 60.0 / bpm
    t0 = offset + (int(ref["firstBeatAtExcerptBar"]) - 1) * bar
    period = float(decoded.get("lengthBeats") or 0.0)
    repeats = int(ref.get("repeats", 1))
    if repeats > 1 and period <= 0:
        raise ValueError(f"reference {ref['id']}: repeats needs lengthBeats")
    chords = [{**c, "startBeat": c["startBeat"] + r * period} for r in range(repeats) for c in decoded["chords"]]
    spans, rests = [], []
    for c in chords:
        a = max(t0 + c["startBeat"] * beat, 0.0)
        b = min(t0 + (c["startBeat"] + c["durationBeats"]) * beat, dur)
        if b - a <= 1e-3:
            continue
        if not c["symbol"]:
            rests.append((round(a, 6), round(b, 6)))
            continue
        k = int((a - offset + 1e-6) // bar) + 1
        spans.append({"reference": ref["id"], "excerptBar": k, "beat": round((a - offset - (k - 1) * bar) / beat + 1, 2),
                      "chord": c["symbol"], "start": round(a, 6), "end": round(b, 6), "appBar": None,
                      "screenshot": None, "unsupported": c.get("unsupported", [])})
    return spans, rests


def apply_precedence(base: list[dict], over: list[dict], over_rests: list[tuple[float, float]]) -> list[dict]:
    """Spans of a higher-precedence reference replace the base spans in the time they cover
    (rests included); the replaced base chords are attached for comparison."""
    lo = min([s["start"] for s in over] + [a for a, _ in over_rests], default=None)
    hi = max([s["end"] for s in over] + [b for _, b in over_rests], default=None)
    if lo is None:
        return base
    for s in over:
        under = [b for b in base if b["start"] < s["end"] - 1e-3 and b["end"] > s["start"] + 1e-3]
        s["otherReference"] = [b["chord"] for b in under]
        s["otherReferenceIds"] = sorted({b.get("reference", "app") for b in under})
    kept = []
    for b in base:
        if b["end"] <= lo + 1e-3 or b["start"] >= hi - 1e-3:
            kept.append(b)
        elif b["start"] < lo:
            kept.append({**b, "end": lo})
        elif b["end"] > hi:
            kept.append({**b, "start": hi})
    return sorted(kept + over, key=lambda x: x["start"])


def quiet_spans(feat: dict, *, bpm: float, offset: float, dur: float, below_median_db: float = 18.0) -> list[tuple[float, float]]:
    """Bars whose level is far below the excerpt's median (a stop / break): automatic chords
    there are detections in near-silence and are not kept when no reference covers them."""
    t, rms = feat["times"], feat["rms"]
    db = 20 * np.log10(np.maximum(rms, 1e-9))
    med = float(np.median(db))
    bar = 240.0 / bpm
    out = []
    a = offset
    while a < dur - 1e-6:
        sel = (t >= a) & (t < min(a + bar, dur))
        # median frame level: "most of the bar is near-silent" (a loud pickup does not hide a stop)
        if sel.any() and float(np.median(db[sel])) < med - below_median_db:
            out.append((round(max(a, 0.0), 6), round(min(a + bar, dur), 6)))
        a += bar
    return out


def merge_external(music: dict, scored: list[dict], xc: dict, *, date: str,
                   quiet: list[tuple[float, float]] | None = None) -> dict:
    """Excerpt music.json with the cross-checked chords in place of the automatic ones."""
    auto = segments_from_music(music)
    ref_desc = {"app": xc["source"]["kind"]}
    for r in xc.get("references", []):
        ref_desc[r["id"]] = r.get("description") or r["id"]
    ext_segs = []
    for s in scored:
        sc = s["score"]
        lvl = sc["level"]
        cls = "detected_chord" if lvl in ("high", "medium") else "unverified_hypothesis"
        status = {"high": "verified", "medium": "needs_review", "low": "needs_review", "conflict": "conflict"}[lvl]
        ref = s.get("reference", "app")
        # an owner decision for a reference also holds where a higher-precedence reference shows
        # exactly the same chord over it (two references agree; the owner chose that chord)
        same = bool(s.get("otherReference")) and all(o == s["chord"] for o in s["otherReference"])
        decision = next((d for d in xc.get("ownerDecisions", [])
                         if lvl in d.get("appliesTo", []) and (d.get("reference", "app") == ref
                                                               or (same and d.get("reference", "app") in s.get("otherReferenceIds", [])))),
                        None)
        note = (f"app bar {s['appBar']} ({s['screenshot']}) vs audio" if ref == "app"
                else f"{ref} reference vs audio" + (f"; app showed {', '.join(s['otherReference'])}" if s.get("otherReference") else ""))
        if s.get("unsupported"):
            note += f"; reference features not decoded: {s['unsupported']}"
        if s.get("otherReference") and not all(compatible(o, s["chord"]) for o in s["otherReference"]) and status == "verified":
            status = "needs_review"   # agrees with the audio but contradicts the other reference: owner decides
        if decision:
            # the owner's explicit choice: the chord is the reference's detection, confirmed by the
            # owner; the measured audio agreement is NOT raised by this
            cls, status = "detected_chord", "approved"
            via = "" if decision.get("reference", "app") == ref else f", {decision.get('reference', 'app')} showed the same chord"
            note += f"; owner decision {decision['date']}: \"{decision['quote']}\" (audio agreement: {lvl}{via})"
        alts = []
        if lvl == "conflict":   # kept even after an owner decision: the record shows what the audio said
            alts = [{"symbol": f"(bass {NAMES[p]})", "basis": "audio bass pitch class, not a chord tone of the external chord"}
                    for p in dict.fromkeys(sc["audioBass"])]
        ext_segs.append(Segment(
            symbol=s["chord"], start=s["start"], end=s["end"], classification=cls,
            confidence={"level": "low" if lvl == "conflict" else lvl, "basis": "cross-check: " + sc["basis"],
                        "score": None, "calibrated": False},
            verification={"status": status, "notes": note},
            sources=[{"type": "external_reference", "reference": ref, "description": ref_desc.get(ref, ref),
                      **({"appBar": s["appBar"], "screenshot": s["screenshot"]} if ref == "app" else {}),
                      **({"otherReference": s["otherReference"]} if s.get("otherReference") else {})},
                     {"type": "audio_evidence", "method": "bass CQT chroma + pYIN, treble chroma (lbe.crosscheck)",
                      "audioBass": [NAMES[p] for p in sc["audioBass"]], "topTreble": sc["topTreble"]}],
            alternatives=alts))
    # automatic segments survive only where no external chord covers the time
    covered = sorted([(e.start, e.end) for e in ext_segs] + list(quiet or []))
    kept = []
    for sg in auto:
        pieces = [(sg.start, sg.end)]
        for a, b in covered:
            nxt = []
            for x, y in pieces:
                if b <= x or a >= y:
                    nxt.append((x, y))
                    continue
                if a > x:
                    nxt.append((x, a))
                if b < y:
                    nxt.append((b, y))
            pieces = nxt
        kept += [replace(sg, start=round(x, 6), end=round(y, 6), progression_index=None)
                 for x, y in pieces if y - x > 0.2]
    segs = sorted(kept + ext_segs, key=lambda s: s.start)
    # one voicing per distinct symbol: repeats of a chord are voiced identically
    idx: dict[str, int] = {}
    segs = [replace(s, progression_index=idx.setdefault(s.symbol, len(idx))) for s in segs]
    tempo, key = music["tempo"], music["key"]
    kx = xc.get("key")
    rev = int(music.get("revision", 1)) + 1
    meta = {
        "id": music["id"], "title": music.get("title", music["id"]), "kind": music.get("kind", "song"),
        "revision": rev, "source": music.get("source", {"type": "manual"}),
        "sampleRate": music["timebase"].get("sampleRate", 48000),
        "key": f"{kx['tonic']} {kx['mode']}" if kx else f"{key['tonic']} {key['mode']}",
        "keySource": "analysis",
        "keyConfidence": ({"level": kx.get("level", "medium"), "basis": kx["basis"], "score": None, "calibrated": False}
                          if kx else key.get("confidence")),
        "bpm": tempo["bpm"], "beatsPerBar": tempo["beatsPerBar"], "offsetSec": tempo.get("offsetSec", 0.0),
        "tempoSource": tempo.get("source", "analysis"), "tempoConfidence": tempo.get("confidence"),
        "durationSec": music["timebase"]["durationSec"],
        "sections": music.get("sections"),
        "history": list(music.get("history", [])) + [{
            "revision": rev, "date": date, "author": "lbe.crosscheck",
            "change": f"{len(ext_segs)} chord spans from the external reference, each scored against the audio; "
                      "automatic chords kept where the reference has no data, except in near-silent bars "
                      f"({', '.join(f'{a:.2f}-{b:.2f} s' for a, b in (quiet or [])) or 'none'}: no chord)"
                      + ("; owner decisions applied" if xc.get("ownerDecisions") else "")}],
    }
    meta = {k: v for k, v in meta.items() if v is not None}
    return build_from_segments(segs, meta=meta, loop=False)
