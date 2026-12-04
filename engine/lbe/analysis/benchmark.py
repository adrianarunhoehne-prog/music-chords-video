"""Chord / note / key / tempo benchmark on synthetic audio with known ground truth.

The audio is rendered by our own sound engine from authored progressions, so the true
chords and notes are known exactly. This measures whether the analysis pipeline can
recover them. Limitation: synthetic, clean, drum-free and vocal-free audio is far easier
than a real mix; these numbers are an upper bound, not a guarantee for real songs.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import mir_eval
import numpy as np

from ..arrangement import build_from_progression
from ..audio import render_audio
from ..data import sha256_file
from ..theory import midi_to_hz, parse_chord
from ..verification import verify
from . import pipeline

HARTE = {"maj": "maj", "min": "min", "dim": "dim", "aug": "aug", "sus2": "sus2", "sus4": "sus4", "power": "5",
         "maj6": "maj6", "min6": "min6", "dom7": "7", "maj7": "maj7", "min7": "min7", "minmaj7": "minmaj7",
         "hdim7": "hdim7", "dim7": "dim7", "dom7sus4": "sus4(b7)", "aug7": "aug(b7)", "dom7b5": "(3,b5,b7)",
         "add9": "maj(9)", "madd9": "min(9)", "add11": "maj(11)", "six9": "maj6(9)", "dom9": "9",
         "maj9": "maj9", "min9": "min9", "dom7b9": "7(b9)", "dom7s9": "7(#9)", "dom11": "11", "min11": "min11",
         "maj7s11": "maj7(#11)", "dom13": "13", "maj13": "maj13", "min13": "min13"}
BASS_DEGREE = {1: "b2", 2: "2", 3: "b3", 4: "3", 5: "4", 6: "b5", 7: "5", 8: "b6", 9: "6", 10: "b7", 11: "7"}

BENCH_SPECS = [
    {"id": "bench-a-minor-triads", "key": "A minor", "bpm": 96, "preset": "orchestral",
     "progression": ["Am", "F", "C", "G", "Am", "Dm", "E7", "Am"], "beats": 4},
    {"id": "bench-eb-sevenths", "key": "Eb major", "bpm": 84, "preset": "signature_emotional",
     "progression": ["Ebmaj7", "Cm7", "Fm7", "Bb7sus4", "Bb7", "Gm7", "Cm9", "Abmaj7"], "beats": 4},
    {"id": "bench-e-inversions", "key": "E major", "bpm": 110, "preset": "digital_atmos",
     "progression": ["E", "B/D#", "C#m", "A", "E/G#", "F#m7", "Bsus4", "B"], "beats": 4},
    {"id": "bench-d-color", "key": "D major", "bpm": 76, "preset": "signature_emotional",
     "progression": ["Dmaj9", "Bm7", "Gmaj7", "A6", "F#m7b5", "B7", "Em9", "Asus2"], "beats": 4},
]


def add_drums(wav: Path, bpm: float, out: Path) -> Path:
    """Mix a simple synthetic kit (kick on 1 and 3, snare-ish noise on 2 and 4, closed hats
    on eighths) under the benchmark audio: makes tempo estimation testable and adds the
    broadband noise a real mix has. Deterministic."""
    import soundfile as sf
    x, sr = sf.read(str(wav), always_2d=True)
    n = len(x)
    rng = np.random.default_rng(3)
    spb = 60.0 / bpm
    kit = np.zeros(n)
    t_k = np.arange(int(0.25 * sr)) / sr
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-t_k * 30)) * t_k) * np.exp(-t_k * 12)
    t_s = np.arange(int(0.18 * sr)) / sr
    snare = rng.standard_normal(len(t_s)) * np.exp(-t_s * 22) * 0.5
    t_h = np.arange(int(0.05 * sr)) / sr
    hat = np.diff(np.concatenate([[0], rng.standard_normal(len(t_h))])) * np.exp(-t_h * 80) * 0.12
    beat = 0
    while beat * spb < n / sr:
        for sub in (0, 0.5):
            pos = int((beat + sub) * spb * sr)
            if pos >= n:
                continue
            seg = [(hat, 1.0)]
            if sub == 0:
                seg.append((kick, 0.9) if beat % 2 == 0 else (snare, 0.6))
            for sample, g in seg:
                k = min(len(sample), n - pos)
                kit[pos:pos + k] += g * sample[:k]
        beat += 1
    x = x + 0.5 * kit[:, None]
    x /= max(1.0, np.abs(x).max() / 0.95)
    sf.write(str(out), x.astype(np.float32), sr, subtype="PCM_24")
    return out


def harte(symbol: str) -> str:
    if symbol == "N":
        return "N"
    ch = parse_chord(symbol)
    lab = f"{ch.root.ascii}:{HARTE[ch.quality.key]}"
    if ch.bass is not None and ch.bass.pc != ch.root.pc:
        lab += "/" + BASS_DEGREE[(ch.bass.pc - ch.root.pc) % 12]
    return lab


def evaluate_chords(ref: list[tuple[float, float, str]], est: list[tuple[float, float, str]]) -> dict:
    ri = np.array([[a, b] for a, b, _ in ref])
    rl = [harte(s) for *_, s in ref]
    ei = np.array([[a, b] for a, b, _ in est]) if est else np.array([[0.0, ri[-1, 1]]])
    el = [harte(s) for *_, s in est] if est else ["N"]
    scores = mir_eval.chord.evaluate(ri, rl, ei, el)
    return {k: round(float(v), 4) for k, v in scores.items()
            if k in ("root", "majmin", "majmin_inv", "mirex", "thirds", "sevenths", "sevenths_inv", "tetrads")}


def evaluate_notes(ref_notes: list[dict], est_notes: list[dict]) -> dict:
    if not est_notes:
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    ri = np.array([[n["start"], n["end"]] for n in ref_notes])
    rp = np.array([midi_to_hz(n["midi"]) for n in ref_notes])
    ei = np.array([[n["start"], n["end"]] for n in est_notes])
    ep = np.array([midi_to_hz(n["midi"]) for n in est_notes])
    p, r, f, _ = mir_eval.transcription.precision_recall_f1_overlap(ri, rp, ei, ep, onset_tolerance=0.08,
                                                                      offset_ratio=None)
    return {"precision": round(float(p), 4), "recall": round(float(r), 4), "f1": round(float(f), 4)}


def confidence_check(ref: list[tuple[float, float, str]], segments) -> dict:
    """For each confidence level: share of segments whose root / exact chord matches the
    reference at the segment midpoint. Shows how much a level can be trusted."""
    out: dict = {}
    for s in segments:
        mid = (s.start + s.end) / 2
        truth = next((sym for a, b, sym in ref if a <= mid < b), None)
        if truth is None:
            continue
        t, e = parse_chord(truth), parse_chord(s.symbol)
        d = out.setdefault(s.confidence["level"], {"n": 0, "rootOk": 0, "exactOk": 0})
        d["n"] += 1
        d["rootOk"] += int(t.root.pc == e.root.pc)
        d["exactOk"] += int(t.root.pc == e.root.pc and sorted(t.pitch_classes) == sorted(e.pitch_classes)
                            and t.bass_pc == e.bass_pc)
    return out


def run_case(spec: dict, work: Path) -> dict:
    prog = [{"symbol": s, "beats": spec["beats"]} for s in spec["progression"]]
    music = build_from_progression({"id": spec["id"], "title": spec["id"], "kind": "test", "key": spec["key"],
                                    "bpm": spec["bpm"], "beatsPerBar": 4, "progression": prog,
                                    "form": [{"label": "pass", "slice": [0, len(prog)]}] * 2})
    adir = work / spec["id"]
    meta = render_audio(music, adir, preset=spec["preset"], write_stems=False)
    wav = adir / meta["file"]
    if spec.get("drums", True):
        wav = add_drums(wav, spec["bpm"], adir / "with_drums.wav")
    summary = pipeline.run(wav, adir / "analysis", sha256_file(wav))
    segments, rows = verify(summary)
    ref = [(c["start"], c["end"], c["symbol"]) for c in music["chords"]]
    est = [(s.start, s.end, s.symbol) for s in segments]
    # notes: transcription vs. all reference note events (re-struck notes only count once per tie)
    notes = evaluate_notes(music["noteEvents"], summary.get("notes") or [])
    ks = summary["key"]["krumhanslSchmuckler"][0]
    k_true = parse_chord(spec["key"].split()[0]).root.pc
    return {
        "id": spec["id"], "preset": spec["preset"], "trueKey": spec["key"], "trueBpm": spec["bpm"],
        "estKeyKS": f"{ks['tonic']} {ks['mode']}",
        "estKeyEssentia": (summary["key"]["essentia"] or {}).get("tonic", "") + " " + (summary["key"]["essentia"] or {}).get("mode", ""),
        "keyCorrect": parse_chord(ks["tonic"]).root.pc == k_true and ks["mode"] == spec["key"].split()[1],
        "estBpm": summary["tempo"]["bpm"],
        "chordScores": evaluate_chords(ref, est),
        "noteScores": notes,
        "levels": {lvl: sum(1 for r in rows if r.get("level") == lvl) for lvl in ("high", "medium", "low")},
        "confidenceCheck": confidence_check(ref, segments),
        "estimated": [f"{s.symbol}@{s.start:.2f}" for s in segments],
        "reference": [f"{c['symbol']}@{c['start']:.2f}" for c in music["chords"]],
    }


def run_all(out_json: str | Path, keep_dir: str | Path | None = None) -> dict:
    work = Path(keep_dir) if keep_dir else Path(tempfile.mkdtemp(prefix="lbe-bench-"))
    results = [run_case(s, work) for s in BENCH_SPECS]
    agg = {}
    for k in results[0]["chordScores"]:
        agg[k] = round(float(np.mean([r["chordScores"][k] for r in results])), 4)
    conf: dict = {}
    for r in results:
        for lvl, d in r["confidenceCheck"].items():
            c = conf.setdefault(lvl, {"n": 0, "rootOk": 0, "exactOk": 0})
            for k in c:
                c[k] += d[k]
    report = {"cases": results, "meanChordScores": agg, "confidenceByLevel": conf,
              "meanNoteF1": round(float(np.mean([r["noteScores"]["f1"] for r in results])), 4),
              "keyAccuracy": sum(r["keyCorrect"] for r in results) / len(results),
              "limitations": "synthetic, drum-free, vocal-free audio from our own synthesizer; real mixes will score lower"}
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(json.dumps(report, indent=2) + "\n")
    return report
