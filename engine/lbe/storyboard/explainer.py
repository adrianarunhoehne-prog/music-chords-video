"""Musical explainer: turns approved music data into short, accessible English captions.

Every sentence is generated from the data (chord tones, key, voice movements), so the
text can never disagree with what is heard and shown. Captions stay short (<= ~70
characters per line, max two lines) for vertical video.
"""
from __future__ import annotations

from ..theory import chord_context, parse_chord, parse_key, to_display

FUNCTION_PHRASE = {
    "tonic": "home",
    "supertonic": "sets up the pull home",
    "mediant": "a soft step away",
    "subdominant": "lifts away from home",
    "dominant": "pulls back home",
    "submediant": "home's minor relative",
    "leading tone": "tension, leaning home",
    "subtonic": "a step below home",
}
# In a minor key the 3rd, 6th and 7th degrees carry major chords: different words.
FUNCTION_PHRASE_MINOR = {
    **FUNCTION_PHRASE,
    "mediant": "home's major relative",
    "submediant": "a warm move away from home",
    "subtonic": "a whole step below home",
}
QUALITY_PHRASE = {
    "maj7": "a soft major 7th on top",
    "min7": "mellow minor 7th colour",
    "min9": "the 9th adds shimmer",
    "maj9": "a glowing 9th on top",
    "dom9": "dominant pull plus a bright 9th",
    "dom7": "the 7th adds pull",
    "dom7sus4": "the 4th hangs, wanting to fall",
    "sus4": "the 4th hangs, wanting to fall",
    "sus2": "open and unresolved",
    "maj6": "a sweet added 6th",
    "min6": "minor with a bittersweet 6th",
    "add9": "an open 9th on top",
    "hdim7": "fragile, half-diminished",
    "dim7": "fully diminished tension",
    "aug": "stretched and restless",
}


def _d(s: str) -> str:
    return to_display(s)


def chord_caption(chord_ev: dict, key_text: str) -> str:
    ch = parse_chord(chord_ev["symbol"])
    key = parse_key(key_text)
    fn = chord_context(chord_ev["symbol"], key_text)  # current rules, not the stored snapshot
    parts = []
    if fn.get("borrowed"):
        outside = [t for t in ch.tones if t.pc not in key.scale_pcs()]
        note = _d(outside[0].spelling.ascii) if outside else ""
        parts.append(f"borrowed from {_d(fn['borrowedFrom'])}" + (f": the {note} darkens it" if note else ""))
    elif fn.get("secondaryDominant"):
        parts.append(f"a secondary dominant ({fn['secondaryDominant']})")
    else:
        phrase = (FUNCTION_PHRASE_MINOR if key.mode == "minor" else FUNCTION_PHRASE).get(fn.get("function", ""), "")
        if phrase:
            parts.append(phrase)
    q = QUALITY_PHRASE.get(ch.quality.key)
    if q and not fn.get("borrowed"):
        parts.append(q)
    if ch.inversion == 1:
        parts.append(f"{_d(ch.bass_spelling.ascii)} in the bass")
    text = ", ".join(parts) if parts else ch.quality.name
    return f"**{_d(ch.symbol)}** — {text}."


def change_caption(prev_ev: dict, cur_ev: dict) -> str:
    """Voice-leading caption from the voicing data of two consecutive chords."""
    prev = {v["voiceId"]: v for v in prev_ev["voicing"]}
    held, moves = [], []
    for v in cur_ev["voicing"]:
        if v["voiceId"] == "bass":
            continue
        p = prev.get(v["voiceId"])
        if p is None:
            continue
        if p["midi"] == v["midi"]:
            held.append(v)
        else:
            moves.append((p, v))
    head = f"**{_d(prev_ev['symbol'])} → {_d(cur_ev['symbol'])}**"
    if moves and not held:
        return f"{head}: every upper voice moves."
    if not moves:
        bass_p, bass_c = prev.get("bass"), next((v for v in cur_ev["voicing"] if v["voiceId"] == "bass"), None)
        if bass_p and bass_c and bass_p["midi"] != bass_c["midi"]:
            return f"{head}: all upper notes stay. Only the bass moves."
        return f"{head}: nothing moves but the name."
    n = len(held)
    stay = f"{n} note{'s' if n != 1 else ''} stay{'s' if n == 1 else ''}"
    if len(moves) == 1:
        p, v = moves[0]
        step = abs(v["midi"] - p["midi"])
        size = {1: "a half step", 2: "a whole step"}.get(step, f"{step} half steps")
        direction = "up" if v["midi"] > p["midi"] else "down"
        return f"{head}: {stay}. {_d(p['display'] if 'display' in p else p['name'])} slides {direction} {size}."
    return f"{head}: {stay}, {len(moves)} move by step." if all(abs(v["midi"] - p["midi"]) <= 2 for p, v in moves) \
        else f"{head}: {stay}, {len(moves)} move."


def special_moves(chords: list[dict], key_text: str) -> list[dict]:
    """Detect named harmonic events worth a highlight (rule-based, data-driven)."""
    key = parse_key(key_text)
    out = []
    for i in range(1, len(chords)):
        a, b = chords[i - 1], chords[i]
        ca, cb = parse_chord(a["symbol"]), parse_chord(b["symbol"])
        ra = chord_context(a["symbol"], key_text)["roman"]
        rb = chord_context(b["symbol"], key_text)["roman"]
        if ca.root.pc == cb.root.pc and ca.quality.key in ("sus4", "dom7sus4") and cb.quality.key in ("maj", "dom7"):
            out.append({"type": "sus-resolution", "index": i, "text": f"The suspended 4th of {_d(ca.symbol)} falls to the 3rd of {_d(cb.symbol)}."})
        if ra.startswith("bVII") and cb.root.pc == key.tonic.pc and key.mode == "major":
            out.append({"type": "backdoor", "index": i, "text": f"{_d(ca.symbol)} → {_d(cb.symbol)}: the 'backdoor' way home, from a step below."})
        if ra.startswith("iv") and key.mode == "major":
            out.append({"type": "minor-iv", "index": i - 1, "text": f"{_d(ca.symbol)}: the minor iv, borrowed from the parallel minor."})
        if (ra.startswith("V7") or ra.startswith("V9")) and rb.startswith("I"):
            out.append({"type": "authentic-cadence", "index": i, "text": f"{_d(ca.symbol)} → {_d(cb.symbol)}: dominant to tonic."})
        if set(ca.pitch_classes) - {ca.bass_pc} <= set(cb.pitch_classes) and ca.bass_pc != cb.bass_pc:
            # the text must describe the actual voicing: "only the bass moves" only when every
            # upper voice really keeps its note
            ua = {v["voiceId"]: v for v in a.get("voicing", []) if v["voiceId"] != "bass"}
            ub = {v["voiceId"]: v for v in b.get("voicing", []) if v["voiceId"] != "bass"}
            held = sorted((v for k, v in ua.items() if k in ub and ub[k]["midi"] == v["midi"]), key=lambda v: v["midi"])
            if ua and len(held) == len(ua) == len(ub):
                text = f"{_d(ca.symbol)} and {_d(cb.symbol)} share their upper notes. Only the bass moves."
            elif len(held) >= 2:
                names = [_d(v.get("display", v["name"])) for v in held]
                moving = len(ub) - len(held)
                text = (f"{_d(ca.symbol)} → {_d(cb.symbol)}: {', '.join(names[:-1])} and {names[-1]} stay. "
                        f"Only the bass and {'one more voice' if moving == 1 else f'{moving} more voices'} move.")
            else:
                text = None
            if text:
                out.append({"type": "shared-upper-structure", "index": i, "text": text})
    return out
