"""Arrangement builder: chord segments -> complete MusicData (chords, voicings, note events).

Two entry points share one core:

* ``build_from_progression`` – authored progressions in beats (internal tests, didactic
  material, Format F "what if" variants).
* ``build_from_segments`` – time-based chord segments from the analysis pipeline
  (detected chords, optional transcribed notes and bass notes).
* ``arrange_loop`` – an analysed song excerpt repeated a whole number of times into a
  61–70 s seamless loop (the episode length), chords and their evidence unchanged.

Voicings come from ``lbe.voiceleading``. Every chord and note carries its
classification so a reconstructed voicing is never presented as a transcription.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

from ..data import SCHEMA_VERSION
from ..theory import Chord, harmonic_context, midi_to_name, parse_chord, parse_key
from ..voiceleading import (ChordInput, VLConfig, Voicing, annotate_movements, assign_voice_ids,
                            reconstruct)


@dataclass
class Segment:
    symbol: str
    start: float
    end: float
    classification: str = "detected_chord"
    confidence: dict = field(default_factory=lambda: {"level": "none", "basis": "not assessed", "score": None, "calibrated": False})
    verification: dict = field(default_factory=lambda: {"status": "unverified"})
    sources: list = field(default_factory=list)
    alternatives: list = field(default_factory=list)
    detected_notes: list[int] | None = None   # transcribed MIDI notes (upper voices)
    fixed_bass: int | None = None              # detected bass MIDI note
    articulation: str = "sustain"              # sustain | build | pulse
    build_step: float = 0.0                    # seconds between entries for "build"
    progression_index: int | None = None       # same index => same voicing
    notes: str = ""


def _spell(midi: int, chord: Chord, key) -> tuple[str, str]:
    """Spell a chord tone using the chord's own spelling (B♭9 -> A♭, not G♯)."""
    tone = chord.tone_for_pc(midi % 12)
    sp = tone.spelling if tone else key.spell_pc(midi % 12)
    return midi_to_name(midi, sp), midi_to_name(midi, sp, display=True)


def _beats(t: float, bpm: float, offset: float) -> float:
    # rounded so that float noise (15.9999996) cannot shift a chord into the previous bar
    return round((t - offset) * bpm / 60.0, 6)


def build_from_segments(segments: list[Segment], *, meta: dict, vl: VLConfig | None = None,
                        loop: bool = False, tie_common_tones: bool = True,
                        restrike_bass: bool = True) -> dict:
    key = parse_key(meta["key"])
    bpm = float(meta["bpm"])
    bpb = int(meta.get("beatsPerBar", 4))
    offset = float(meta.get("offsetSec", 0.0))
    chords = [parse_chord(s.symbol) for s in segments]

    # Voicings: one per distinct progression index (repeats are voiced identically),
    # transcribed notes are fixed and preferred over reconstruction.
    vl = vl or VLConfig()
    unique: dict[int, int] = {}
    uniq_inputs: list[ChordInput] = []
    order: list[int] = []
    for i, s in enumerate(segments):
        pidx = s.progression_index if s.progression_index is not None else 10_000 + i
        if pidx not in unique:
            unique[pidx] = len(uniq_inputs)
            uniq_inputs.append(ChordInput(chords[i], fixed_bass=s.fixed_bass,
                                          fixed_upper=s.detected_notes,
                                          fixed_source="transcribed_notes"))
        order.append(unique[pidx])
    uniq_voicings = reconstruct(uniq_inputs, vl, cyclic=loop)
    voicings: list[Voicing] = [uniq_voicings[j] for j in order]
    assignment = assign_voice_ids(voicings)
    moves = annotate_movements(chords, assignment, cyclic=loop)

    voice_ids = assignment.voice_order
    voices = []
    for ci, vid in enumerate(voice_ids):
        voices.append({"id": vid, "role": "bass" if vid == "bass" else "harmony",
                       "label": "Bass" if vid == "bass" else f"Voice {vid[1:]}", "colorIndex": ci})

    chord_events, note_events = [], []
    open_notes: dict[str, dict] = {}
    nid = 0
    for i, (s, ch, v) in enumerate(zip(segments, chords, voicings)):
        cid = f"c{i + 1:03d}"
        ctx = harmonic_context(key, ch)
        beat0 = _beats(s.start, bpm, offset)
        voicing = []
        per = assignment.per_chord[i]
        vclass = v.source if v.source != "reconstructed_voicing" else (
            "authored_test_data" if s.classification == "authored_test_data" else "reconstructed_voicing")
        for vid in voice_ids:
            if vid not in per:
                continue
            m = per[vid]
            name, disp = _spell(m, ch, key)
            tone = ch.tone_for_pc(m % 12)
            voicing.append({
                "voiceId": vid, "midi": m, "name": name, "display": disp,
                "octave": int(name[-1]) if name[-2] != "-" else int(name[-2:]),
                "role": tone.role if tone else "non-chord",
                "velocity": 96 if vid == "bass" else 84,
                "commonTone": moves[i][vid]["commonTone"],
                "movement": moves[i][vid]["movement"],
            })
        ev = {
            "id": cid, "start": round(s.start, 6), "end": round(s.end, 6),
            "startBeat": round(beat0, 4), "endBeat": round(_beats(s.end, bpm, offset), 4),
            "bar": int(beat0 // bpb) + 1, "beatInBar": round(beat0 % bpb + 1, 4),
            **{k: v2 for k, v2 in ch.to_dict().items() if k in ("symbol", "display", "root", "bass", "quality", "qualityName", "inversion", "pitchClasses", "tones")},
            "function": ctx,
            "voicing": voicing,
            "voicingClassification": vclass,
            "classification": s.classification,
            "sources": s.sources,
            "alternatives": s.alternatives,
            "confidence": s.confidence,
            "verification": s.verification,
            "notes": s.notes,
        }
        if s.detected_notes:
            ev["detectedNotes"] = [{"midi": m, "name": midi_to_name(m, prefer_flats=key.prefers_flats)} for m in s.detected_notes]
        chord_events.append(ev)

        # note events
        entry_order = [x for x in voicing]  # bass first, then upper voices low->high
        for k, vv in enumerate(entry_order):
            vid, m = vv["voiceId"], vv["midi"]
            start = s.start + (k * s.build_step if s.articulation == "build" else 0.0)
            start = min(start, s.end - 0.05)
            prev = open_notes.get(vid)
            contiguous = prev is not None and abs(prev["end"] - s.start) < 1e-6
            can_tie = (tie_common_tones and s.articulation == "sustain" and contiguous
                       and prev["midi"] == m and not (vid == "bass" and restrike_bass))
            if can_tie:
                prev["end"] = round(s.end, 6)
                continue
            nid += 1
            ne = {
                "id": f"n{nid:04d}", "voiceId": vid, "chordId": cid,
                "start": round(start, 6), "end": round(s.end, 6), "midi": m,
                "name": vv["name"], "display": vv["display"], "velocity": vv["velocity"],
                "classification": "didactic_reconstruction" if s.articulation == "build" else vclass,
                "tiedFromPrevious": False,
                "articulation": "build" if s.articulation == "build" else ("restrike" if contiguous and prev and prev["midi"] == m else "sustain"),
            }
            note_events.append(ne)
            open_notes[vid] = ne
        # voices absent from this chord end here
        for vid in list(open_notes):
            if vid not in per:
                open_notes.pop(vid)

    duration = round(float(meta.get("durationSec", segments[-1].end)), 6)
    if loop and tie_common_tones:
        # a common tone across the loop seam is held, exactly like inside the loop: the first
        # note continues the last one (audio sustains through the seam, the dot does not flash)
        firsts = {n["voiceId"]: n for n in note_events if abs(n["start"]) < 1e-6}
        for n in note_events:
            f = firsts.get(n["voiceId"])
            if f is not None and f is not n and abs(n["end"] - duration) < 1e-6 and n["midi"] == f["midi"] \
                    and not (n["voiceId"] == "bass" and restrike_bass):
                f["tiedFromPrevious"] = True
                f["articulation"] = "sustain"
    music = {
        "schemaVersion": SCHEMA_VERSION,
        "id": meta["id"],
        "revision": int(meta.get("revision", 1)),
        "title": meta.get("title", meta["id"]),
        "kind": meta.get("kind", "song"),
        "source": meta.get("source", {"type": "manual"}),
        "timebase": {"sampleRate": int(meta.get("sampleRate", 48000)), "durationSec": duration, "loop": loop},
        "tempo": {"bpm": bpm, "beatsPerBar": bpb, "beatUnit": 4, "offsetSec": offset,
                  "source": meta.get("tempoSource", "authored"),
                  **({"confidence": meta["tempoConfidence"]} if "tempoConfidence" in meta else {})},
        "key": {"tonic": key.tonic.ascii, "mode": key.mode, "source": meta.get("keySource", "authored"),
                **({"confidence": meta["keyConfidence"]} if "keyConfidence" in meta else {})},
        "voices": voices,
        "chords": chord_events,
        "noteEvents": sorted(note_events, key=lambda n: (n["start"], n["voiceId"])),
        "sections": meta.get("sections", []),
        "history": meta.get("history", [{"revision": 1, "date": meta.get("date", ""), "author": "lbe.arrangement",
                                          "change": "initial build"}]),
    }
    return music


def build_from_progression(spec: dict, *, vl: VLConfig | None = None) -> dict:
    """Authored progression (beats) -> MusicData.

    spec = {id, title, kind, key, bpm, beatsPerBar, progression: [{symbol, beats}],
            form: [{label, slice: [a, b], articulation?, build?: {index, stepBeats}}], loop}
    """
    bpm = float(spec["bpm"])
    spb = 60.0 / bpm
    prog = spec["progression"]
    t = float(spec.get("offsetSec", 0.0))
    segments: list[Segment] = []
    sections = []
    cls = spec.get("classification", "authored_test_data" if spec.get("kind") == "test" else "reimagined_harmony")
    conf = {"level": "ground_truth", "basis": "authored data: the chords are known by construction",
            "score": None, "calibrated": False} if cls == "authored_test_data" else \
           {"level": "none", "basis": "authored, not analysed", "score": None, "calibrated": False}
    for si, part in enumerate(spec["form"]):
        a, b = part["slice"]
        sec_start = t
        for idx in range(a, b):
            p = prog[idx]
            dur = p["beats"] * spb
            build = part.get("build")
            is_build = build is not None and build.get("index") == idx
            segments.append(Segment(
                symbol=p["symbol"], start=t, end=t + dur, classification=cls, confidence=conf,
                verification={"status": "not_applicable" if cls == "authored_test_data" else "unverified",
                              "notes": "synthetic test data" if cls == "authored_test_data" else ""},
                sources=[{"method": "authored", "symbol": p["symbol"]}],
                articulation="build" if is_build else part.get("articulation", "sustain"),
                build_step=(build or {}).get("stepBeats", 0) * spb if is_build else 0.0,
                progression_index=idx,
            ))
            t += dur
        sections.append({"id": f"s{si + 1}", "label": part.get("label", f"part {si + 1}"),
                         "start": round(sec_start, 6), "end": round(t, 6),
                         "arrangement": part.get("articulation", "sustain")})
    meta = {**spec, "durationSec": t, "sections": sections,
            "source": spec.get("source", {"type": "synthetic", "description": "authored progression"})}
    return build_from_segments(segments, meta=meta, vl=vl, loop=bool(spec.get("loop", False)))


def segments_from_music(music: dict) -> list[Segment]:
    """Chord events of a MusicData back into segments (classification, confidence, evidence and
    transcribed notes kept; the detected bass stays fixed where the analysis confirmed it)."""
    segs = []
    for i, c in enumerate(music["chords"]):
        bass = next((v["midi"] for v in c.get("voicing", []) if v["voiceId"] == "bass"), None)
        src_bass = next((x.get("midi") for x in c.get("sources", []) if str(x.get("method", "")).startswith("bass")), None)
        segs.append(Segment(symbol=c["symbol"], start=c["start"], end=c["end"],
                            classification=c["classification"], confidence=c["confidence"],
                            verification=c["verification"], sources=c.get("sources", []),
                            alternatives=c.get("alternatives", []),
                            detected_notes=[d["midi"] for d in c.get("detectedNotes", [])] or None,
                            fixed_bass=bass if bass is not None and bass == src_bass else None,
                            progression_index=i, notes=c.get("notes", "")))
    return segs


def loop_repeats(excerpt_sec: float, *, target: float = 66.0, lo: float = 61.0, hi: float = 70.0) -> int | None:
    """Whole number of repeats whose total length is inside [lo, hi] and closest to target."""
    fits = [k for k in range(1, 41) if lo - 1e-6 <= k * excerpt_sec <= hi + 1e-6]
    return min(fits, key=lambda k: abs(k * excerpt_sec - target)) if fits else None


def arrange_loop(music: dict, *, repeats: int | None = None, target: float = 66.0, lo: float = 61.0,
                 hi: float = 70.0, date: str = "") -> dict:
    """Analysed excerpt (not a loop) -> episode-length seamless loop.

    The excerpt is repeated a whole number of times, so the end leads back into the start
    exactly as the song does when the section repeats. Nothing new is added: chord symbols,
    classifications, confidence, verification and transcribed notes are copied; gaps stay
    gaps. Voicings are re-optimised cyclically so the seam is voiced like any other change.
    """
    if music["timebase"].get("loop"):
        raise ValueError("music.json is already a loop; arrange works on an analysed excerpt")
    d = float(music["timebase"]["durationSec"])
    k = repeats or loop_repeats(d, target=target, lo=lo, hi=hi)
    if not k:
        fits = ", ".join(f"{lo / n:.1f}–{hi / n:.1f} s ({n}×)" for n in range(1, 6))
        raise ValueError(f"no whole number of repeats of the {d:.2f} s excerpt gives {lo:.0f}–{hi:.0f} s. "
                         f"Excerpt lengths that fit: {fits}. Choose the section boundaries accordingly.")
    base = segments_from_music(music)
    segs = [replace(sg, start=round(sg.start + r * d, 6), end=round(sg.end + r * d, 6))
            for r in range(k) for sg in base]
    label = (music.get("sections") or [{"label": "excerpt"}])[0]["label"]
    rev = int(music.get("revision", 1)) + 1
    src = dict(music.get("source", {"type": "manual"}))
    src["description"] = f"analysed excerpt ({d:.3f} s) repeated {k}× as a seamless loop (lbe arrange)"
    tempo, key = music["tempo"], music["key"]
    meta = {
        "id": music["id"], "title": music.get("title", music["id"]), "kind": music.get("kind", "song"),
        "revision": rev, "source": src, "sampleRate": music["timebase"].get("sampleRate", 48000),
        "key": f"{key['tonic']} {key['mode']}", "keySource": key.get("source", "analysis"),
        "bpm": tempo["bpm"], "beatsPerBar": tempo["beatsPerBar"], "offsetSec": tempo.get("offsetSec", 0.0),
        "tempoSource": tempo.get("source", "analysis"), "durationSec": round(k * d, 6),
        "sections": [{"id": f"s{r + 1}", "label": f"{label} ({r + 1}/{k})", "start": round(r * d, 6),
                      "end": round((r + 1) * d, 6), "arrangement": "sustain"} for r in range(k)],
        "history": list(music.get("history", [])) + [{
            "revision": rev, "date": date, "author": "lbe.arrange",
            "change": f"excerpt repeated {k}× ({k * d:.3f} s) as a seamless loop; chords, classifications "
                      "and confidence unchanged; voicings re-optimised cyclically"}],
    }
    if "confidence" in key:
        meta["keyConfidence"] = key["confidence"]
    if "confidence" in tempo:
        meta["tempoConfidence"] = tempo["confidence"]
    return build_from_segments(segs, meta=meta, loop=True)


def parse_bar_plan(text: str) -> list[tuple[int, int]]:
    """'18-33,18-33,34-37' -> [(18, 33), (18, 33), (34, 37)] (bars of the analysed excerpt, inclusive)."""
    plan = []
    for part in text.replace(" ", "").split(","):
        f, _, l = part.partition("-")
        plan.append((int(f), int(l or f)))
    if not plan or any(f < 1 or l < f for f, l in plan):
        raise ValueError(f"bar plan '{text}': use ranges like 18-33,18-33,34-37")
    return plan


def arrange_bars(music: dict, plan: list[tuple[int, int]], *, labels: list[str] | None = None, lo: float = 61.0,
                 hi: float = 70.0, date: str = "") -> dict:
    """Analysed excerpt -> seamless loop played from bar ranges of the excerpt (e.g. the chorus
    twice, then the ending). Like `arrange_loop`, nothing new is added: chords, classifications,
    confidence and verification are copied from the bars they come from. Every range is whole bars;
    a range cut short by the end of the excerpt is padded to its full bar length by holding its
    last chord. Each section records the excerpt time it comes from (`sourceStart`/`sourceEnd`),
    so charts and listening checks can show the original song time."""
    if music["timebase"].get("loop"):
        raise ValueError("music.json is already a loop; arrange works on an analysed excerpt")
    tempo, key = music["tempo"], music["key"]
    bar, off, d = 240.0 / tempo["bpm"], float(tempo.get("offsetSec", 0.0)), float(music["timebase"]["durationSec"])
    nbars = int(round((d - off) / bar + 0.49))
    base = segments_from_music(music)
    segs, sections, t = [], [], 0.0
    for i, (f, l) in enumerate(plan):
        if l > nbars:
            raise ValueError(f"bar {l} is outside the excerpt (bars 1–{nbars})")
        a, b_full = off + (f - 1) * bar, off + l * bar
        b = min(b_full, d)
        part = []
        for sg in base:
            x, y = max(sg.start, a), min(sg.end, b)
            if y - x > 0.05:
                part.append(replace(sg, start=round(t + x - a, 6), end=round(t + y - a, 6)))
        if part and b < b_full and abs(part[-1].end - (t + b - a)) < 1e-3:
            part[-1] = replace(part[-1], end=round(t + b_full - a, 6))   # hold the last chord to the bar line
        segs += part
        sections.append({"id": f"s{i + 1}", "label": labels[i] if labels and i < len(labels) else f"bars {f}-{l}",
                         "start": round(t, 6), "end": round(t + b_full - a, 6), "arrangement": "sustain",
                         "sourceStart": round(a, 6), "sourceEnd": round(b, 6), "sourceBars": [f, l]})
        t += b_full - a
    if not lo - 1e-6 <= t <= hi + 1e-6:
        raise ValueError(f"the bar plan gives {t:.2f} s ({round(t / bar)} bars); it must be {lo:.0f}–{hi:.0f} s "
                         f"= {int(-(-lo // bar))}–{int(hi // bar)} bars at {tempo['bpm']:g} BPM")
    plan_txt = ", ".join(f"{f}-{l}" for f, l in plan)
    rev = int(music.get("revision", 1)) + 1
    src = dict(music.get("source", {"type": "manual"}))
    src["description"] = f"bars {plan_txt} of the analysed excerpt played as a seamless loop (lbe arrange --bars)"
    meta = {
        "id": music["id"], "title": music.get("title", music["id"]), "kind": music.get("kind", "song"),
        "revision": rev, "source": src, "sampleRate": music["timebase"].get("sampleRate", 48000),
        "key": f"{key['tonic']} {key['mode']}", "keySource": key.get("source", "analysis"),
        "bpm": tempo["bpm"], "beatsPerBar": tempo["beatsPerBar"], "offsetSec": 0.0,
        "tempoSource": tempo.get("source", "analysis"), "durationSec": round(t, 6), "sections": sections,
        "history": list(music.get("history", [])) + [{
            "revision": rev, "date": date, "author": "lbe.arrange",
            "change": f"bars {plan_txt} of the excerpt as a {t:.3f} s seamless loop; chords, classifications and "
                      "confidence unchanged; voicings re-optimised cyclically"}],
    }
    if "confidence" in key:
        meta["keyConfidence"] = key["confidence"]
    if "confidence" in tempo:
        meta["tempoConfidence"] = tempo["confidence"]
    return build_from_segments(segs, meta=meta, loop=True)


def bar_sources(music: dict) -> list[dict]:
    """Each bar of music.json -> where it comes from in the analysed excerpt
    ({bar, start, sourceStart, sourceBar}); without a bar plan the excerpt time is the time itself."""
    tempo = music["tempo"]
    bar, off, d = 240.0 / tempo["bpm"], float(tempo.get("offsetSec", 0.0)), float(music["timebase"]["durationSec"])
    secs = [s for s in music.get("sections") or [] if "sourceStart" in s]
    out, k, t = [], 1, off
    while t < d - 1e-3:
        s = next((s for s in secs if s["start"] - 1e-6 <= t < s["end"] - 1e-6), None)
        if s:
            src = s["sourceStart"] + (t - s["start"])
            sb = s["sourceBars"][0] + int(round((t - s["start"]) / bar))
        else:
            src, sb = t, None
        out.append({"bar": k, "start": round(t, 6), "sourceStart": round(src, 6), "sourceBar": sb,
                    "sectionStart": bool(s) and abs(t - s["start"]) < 1e-6})
        k, t = k + 1, t + bar
    return out
