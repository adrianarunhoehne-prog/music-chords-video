"""Decode a Hooktheory clipboard export ("hooktheory-clipboard-v1") into chord symbols.

Hooktheory stores chords as scale degrees of a key: root = degree 1–7, type 5 = triad,
7 = seventh chord, the quality follows the key's mode (or a borrowed mode), inversion
0–3, plus applied (secondary) chords. TheoryTabs are human transcriptions. Here they are an
external reference that is scored against the audio like every other reference
(`lbe crosscheck`), never trusted blindly.

Applied chords: the clipboard holds a classic list (`chords`, `beat` 1-based) and a modern
payload (`modern.payload.chords`, 480 ticks per beat). In the export this was written against,
one applied dominant appears as root 1 / applied 5 (classic) and root 5 / applied 1 (modern).
Read as function V7 applied to degree 1, both give the same chord. Applied functions other than
V, vii, IV and ii, and any adds / omits / alterations / suspensions, are not decoded: they are
listed in `unsupported`, so the chord is checked by hand rather than guessed.
"""
from __future__ import annotations

from ..theory import parse_key, roman_numeral
from ..theory.chords import make_chord, transpose_spelling

TICKS_PER_BEAT = 480
MODES = {"major": [0, 2, 4, 5, 7, 9, 11], "ionian": [0, 2, 4, 5, 7, 9, 11], "dorian": [0, 2, 3, 5, 7, 9, 10],
         "phrygian": [0, 1, 3, 5, 7, 8, 10], "lydian": [0, 2, 4, 6, 7, 9, 11], "mixolydian": [0, 2, 4, 5, 7, 9, 10],
         "minor": [0, 2, 3, 5, 7, 8, 10], "aeolian": [0, 2, 3, 5, 7, 8, 10], "locrian": [0, 1, 3, 5, 6, 8, 10],
         "harmonicminor": [0, 2, 3, 5, 7, 8, 11], "phrygiandominant": [0, 1, 4, 5, 7, 8, 10]}
MAJOR = MODES["major"]
TRIADS = {(4, 7): "maj", (3, 7): "min", (3, 6): "dim", (4, 8): "aug"}
SEVENTHS = {(4, 7, 11): "maj7", (4, 7, 10): "dom7", (3, 7, 10): "min7", (3, 6, 10): "hdim7", (3, 6, 9): "dim7",
            (3, 7, 11): "minmaj7", (4, 8, 10): "aug7"}
# applied function (degree in the major key of the target) -> (interval name, triad, seventh)
APPLIED = {5: ("5", "maj", "dom7"), 7: ("7", "dim", "hdim7"), 4: ("4", "maj", "maj7"), 2: ("2", "min", "min7")}


def _degree_name(semitones: int, degree: int) -> str:
    diff = semitones - MAJOR[degree - 1]
    return {-2: "bb", -1: "b", 0: "", 1: "#"}[diff] + str(degree)


def _scale(key_tonic, mode: str):
    steps = MODES[mode.replace(" ", "").replace("_", "").lower()]
    return [(transpose_spelling(key_tonic, _degree_name(st, d + 1)), st) for d, st in enumerate(steps)]


def _quality(steps: list[int], degree: int, seventh: bool) -> str | None:
    i = degree - 1
    rel = [(steps[(i + k) % 7] - steps[i]) % 12 for k in (2, 4, 6)]
    return SEVENTHS.get(tuple(rel)) if seventh else TRIADS.get(tuple(rel[:2]))


def decode_chord(c: dict, tonic, mode: str, *, modern: bool) -> tuple[str | None, list[str]]:
    """One Hooktheory chord -> (symbol or None for a rest, unsupported features)."""
    if c.get("isRest"):
        return None, []
    unsupported = [f"{k}: {c[k]}" for k in ("adds", "omits", "alterations", "suspensions", "substitutions") if c.get(k)]
    if c.get("pedal"):
        unsupported.append(f"pedal: {c['pedal']}")
    seventh = int(c.get("type", 5)) == 7
    borrowed = c.get("borrowed") or ""
    use_mode = borrowed if isinstance(borrowed, str) and borrowed.replace(" ", "").lower() in MODES else mode
    if borrowed and use_mode == mode:
        unsupported.append(f"borrowed: {borrowed}")
    scale = _scale(tonic, use_mode)
    steps = [st for _, st in scale]
    applied = int(c.get("applied") or 0)
    if applied:
        func, target = (int(c["root"]), applied) if modern else (applied, int(c["root"]))
        if func not in APPLIED:
            return None, unsupported + [f"applied function {func} of degree {target}"]
        interval, tri, sev = APPLIED[func]
        root_sp = transpose_spelling(scale[target - 1][0], interval)
        quality = sev if seventh else tri
        tones = None
    else:
        root_sp = scale[int(c["root"]) - 1][0]
        quality = _quality(steps, int(c["root"]), seventh)
        if quality is None:
            return None, unsupported + ["no diatonic quality"]
    chord = make_chord(root_sp, quality)
    inv = int(c.get("inversion") or 0)
    if inv:
        tones = [t.spelling for t in chord.tones]
        if inv < len(tones):
            chord = make_chord(root_sp, quality, bass=tones[inv])
        else:
            unsupported.append(f"inversion {inv}")
    return chord.symbol, unsupported


def decode(clip: dict) -> dict:
    """Clipboard export -> key and a list of chords with beat positions (0-based beats)."""
    payload = (clip.get("modern") or {}).get("payload")
    modern = bool(payload and payload.get("chords"))
    keys = (payload or {}).get("keys") if modern else clip.get("keys")
    if not keys:
        raise ValueError("no key in the Hooktheory export")
    if len(keys) > 1:
        raise ValueError("key changes in the Hooktheory export are not supported yet")
    tonic_name, mode = keys[0]["tonic"], keys[0].get("scale", "major")
    key = parse_key(f"{tonic_name} {'minor' if mode.lower() in ('minor', 'aeolian') else 'major'}")
    tonic = key.tonic
    out = []
    src = payload["chords"] if modern else clip["chords"]
    for c in src:
        if modern:
            start, dur = c["startTick"] / TICKS_PER_BEAT, c["durationTicks"] / TICKS_PER_BEAT
        else:
            start, dur = float(c["beat"]) - 1.0, float(c["duration"])
        symbol, unsupported = decode_chord(c, tonic, mode, modern=modern)
        entry = {"startBeat": round(start, 4), "durationBeats": round(dur, 4), "symbol": symbol,
                 "rest": bool(c.get("isRest")), "unsupported": unsupported}
        if symbol:
            from ..theory import parse_chord
            try:
                entry["roman"] = roman_numeral(key, parse_chord(symbol))
            except Exception:  # noqa: BLE001 - the roman numeral is only a display aid
                pass
        out.append(entry)
    return {"format": "hooktheory-clipboard-v1" if modern else "hooktheory-classic", "key": f"{tonic_name} {mode}",
            "tonic": tonic_name, "mode": mode, "chords": out,
            "lengthBeats": round(max(e["startBeat"] + e["durationBeats"] for e in out), 4) if out else 0.0}
