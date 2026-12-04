"""Multi-source music verification.

Combines, per detected chord segment:
  A. own template/HMM chord recognition (score, margin, alternatives)
  B. Essentia ChordsDetection (independent algorithm, major/minor vocabulary)
  C. bass analysis (bass chroma + pYIN f0) -> root position / inversion / conflict
  D. Basic Pitch transcription -> pitch-class coverage of the chord tones

Output classifications follow the project rules (PROJECT_SPEC.md §10.2). Confidence
levels are rule-based and explicitly NOT calibrated probabilities.
"""
from __future__ import annotations

import numpy as np

from ..arrangement import Segment
from ..theory import identify, make_chord, parse_chord
from ..theory.pitch import default_spelling

ROOT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def _essentia_overlap(ess: list[dict] | None, start: float, end: float) -> dict | None:
    if not ess:
        return None
    best, best_ov = None, 0.0
    for e in ess:
        ov = min(end, e["end"]) - max(start, e["start"])
        if ov > best_ov:
            best, best_ov = e, ov
    return best


def _family(quality: str) -> str | None:
    if quality in ("maj", "maj7", "dom7", "maj6", "add9", "dom9", "maj9", "six9"):
        return "maj"
    if quality in ("min", "min7", "min6", "min9", "madd9", "minmaj7", "min11"):
        return "min"
    return None


def _note_coverage(notes: list[dict] | None, start: float, end: float, chord_pcs: list[int]) -> dict | None:
    if notes is None:
        return None
    w = np.zeros(12)
    for n in notes:
        ov = min(end, n["end"]) - max(start, n["start"])
        if ov > 0:
            w[n["midi"] % 12] += ov * n.get("amplitude", 0.5)
    if w.sum() <= 0:
        return {"pcsPresent": [], "coverage": 0.0, "outsideShare": None}
    share = w / w.sum()
    present = [int(p) for p in np.where(share >= 0.05)[0]]
    cov = len(set(present) & set(chord_pcs)) / max(1, len(chord_pcs))
    outside = float(sum(share[p] for p in range(12) if p not in chord_pcs))
    return {"pcsPresent": present, "coverage": round(cov, 3), "outsideShare": round(outside, 3),
            "identifyFromNotes": identify(set(present), limit=3)}


def verify(summary: dict, *, min_seg: float = 0.35) -> tuple[list[Segment], list[dict]]:
    from ..theory import parse_key
    kc = key_consensus(summary["key"])
    key = parse_key(f"{kc['tonic']} {kc['mode']}")
    segs = [s for s in summary["chords"]]
    rows, out = [], []
    for i, s in enumerate(segs):
        if s["rootPc"] is None or (s["end"] - s["start"]) < min_seg:
            rows.append({"index": i, "start": s["start"], "end": s["end"], "symbol": s["symbol"],
                         "skipped": "no chord" if s["rootPc"] is None else "segment shorter than min_seg"})
            continue
        try:
            chord = make_chord(key.spell_pc(s["rootPc"]), s["quality"])
        except ValueError:  # e.g. a double-sharp would be needed: fall back to plain spelling
            chord = make_chord(ROOT_NAMES[s["rootPc"]], s["quality"])
        evidence, agree, disagree = [], 0, 0
        # A
        margin = s["margin"] or 0.0
        evidence.append(f"template score {s['score']}, margin to next label {margin}")
        if margin >= 0.03:
            agree += 1
        # B
        e = _essentia_overlap(summary.get("essentiaChords"), s["start"], s["end"])
        ess_info = None
        if e is not None:
            ech = parse_chord(e["symbol"])
            same_root = ech.root.pc == chord.root.pc
            fam = _family(chord.quality.key)
            same_fam = fam is None or fam == ("min" if ech.quality.key == "min" else "maj")
            ess_info = {"symbol": e["symbol"], "strength": e["strength"], "sameRoot": same_root, "sameFamily": same_fam}
            evidence.append(f"Essentia: {e['symbol']} (strength {e['strength']})")
            if same_root and same_fam:
                agree += 1
            elif not same_root:
                disagree += 1
        # C
        b = summary["bass"][i] if summary.get("bass") else None
        bass_pc, slash = None, None
        if b:
            from ..analysis.bass import inversion_decision
            dec = inversion_decision(chord.root.pc, chord.pitch_classes, b)
            bass_pc = dec["bassPc"]
            evidence.append(f"bass: {key.spell_pc(bass_pc).ascii} ({dec['type']}; {dec['evidence']})")
            if dec["type"] == "root":
                agree += 1
            elif dec["type"] == "inversion":
                agree += 1
                tone = chord.tone_for_pc(bass_pc)
                slash = tone.spelling.ascii if tone else key.spell_pc(bass_pc).ascii
            elif dec["type"] == "non_chord_bass":
                disagree += 1
        # D
        cov = _note_coverage(summary.get("notes"), s["start"], s["end"], chord.pitch_classes)
        if cov is not None:
            evidence.append(f"transcribed pitch classes {cov['pcsPresent']}, chord-tone coverage {cov['coverage']}, outside share {cov['outsideShare']}")
            if cov["coverage"] >= 0.66 and (cov["outsideShare"] or 0) <= 0.35:
                agree += 1
            elif cov["coverage"] < 0.34:
                disagree += 1
        root_level = "high" if agree >= 3 and disagree == 0 else ("medium" if agree >= 2 and disagree <= 1 else "low")
        # The exact quality (7ths, 9ths, sus, 6ths) is less reliable than the root
        # (benchmark: high-level roots 100% correct, exact chords ~57%). Extensions need
        # their own evidence: the extension tones must appear in the transcription.
        triad_like = chord.quality.key in ("maj", "min")
        ext_pcs = [t.pc for t in chord.tones if t.role not in ("root", "third", "fifth")]
        ext_confirmed = bool(cov) and all(p in cov["pcsPresent"] for p in ext_pcs)
        if triad_like:
            quality_level = "high" if (ess_info and ess_info["sameFamily"]) else "medium"
        elif ext_confirmed and margin >= 0.05:
            quality_level = "high"
        elif margin >= 0.03:
            quality_level = "medium"
        else:
            quality_level = "low"
        order = ["low", "medium", "high"]
        level = order[min(order.index(root_level), order.index(quality_level))]
        evidence.append(f"root evidence: {root_level}; chord-quality evidence: {quality_level}"
                        + ("" if triad_like else f" (extension tones {'confirmed' if ext_confirmed else 'NOT confirmed'} in transcription)"))
        classification = "detected_chord" if level in ("high", "medium") else "unverified_hypothesis"
        status = "verified" if level == "high" else ("conflict" if disagree >= 2 else "needs_review")
        symbol = chord.symbol + (f"/{slash}" if slash and slash != chord.root.ascii else "")
        try:
            parse_chord(symbol)
        except ValueError:
            symbol = chord.symbol
        fixed_bass = b.get("midi") if (b and b.get("midi") is not None and b["pc"] == (parse_chord(symbol).bass_pc)) else None
        conf = {"level": level, "rootLevel": root_level, "qualityLevel": quality_level,
                "basis": "; ".join(evidence), "score": round(margin, 4), "calibrated": False}
        out.append(Segment(symbol=symbol, start=s["start"], end=s["end"], classification=classification,
                           confidence=conf,
                           verification={"status": status, "notes": "automatic cross-check; requires human analysis approval"},
                           sources=[{"method": "lbe.template_hmm", "symbol": s["symbol"], "score": s["score"], "margin": s["margin"]}]
                           + ([{"method": "essentia.ChordsDetection", **ess_info}] if ess_info else [])
                           + ([{"method": "bass(chroma+pyin)", **{k: v for k, v in b.items()}}] if b else []),
                           alternatives=s["alternatives"], fixed_bass=fixed_bass))
        rows.append({"index": i, "start": s["start"], "end": s["end"], "symbol": symbol, "level": level,
                     "rootLevel": root_level, "qualityLevel": quality_level,
                     "status": status, "agree": agree, "disagree": disagree, "evidence": evidence,
                     "alternatives": s["alternatives"], "essentia": ess_info, "noteCoverage": cov})
    return out, rows


def key_consensus(key_info: dict) -> dict:
    ks = key_info["krumhanslSchmuckler"][0]
    es = key_info.get("essentia")
    agree = es is not None and parse_chord(es["tonic"]).root.pc == parse_chord(ks["tonic"]).root.pc and es["mode"] == ks["mode"]
    tonic = ks["tonic"]
    return {"tonic": default_spelling(parse_chord(tonic).root.pc, prefer_flats=tonic in ("Eb", "Ab", "Bb", "Db")).ascii,
            "mode": ks["mode"],
            "confidence": {"level": "high" if agree else ("medium" if es is None else "low"),
                           "basis": f"Krumhansl-Schmuckler {ks['tonic']} {ks['mode']} ({ks['score']}); "
                                    f"Essentia {es['tonic'] + ' ' + es['mode'] if es else 'n/a'}",
                           "score": ks["score"], "calibrated": False}}
