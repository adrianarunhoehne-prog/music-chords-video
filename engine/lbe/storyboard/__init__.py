"""Storyboard generator: format template + approved music data + creative copy -> storyboard.json.

Scene boundaries snap to chord starts so visual changes land on musical events. The
storyboard is a production plan the renderer executes directly (no free interpretation).
"""
from __future__ import annotations

import json

from ..paths import CONFIG_DIR
from ..theory import to_display
from .explainer import change_caption, chord_caption, special_moves

OVERLAYS = {
    "hook":            {"hookText": True, "chordLabel": True, "chordSmall": True, "noteLabels": False, "keyBpm": False,
                        "quiz": False, "countdown": False, "roman": False, "commonTones": False, "movement": False, "timeline": False},
    "quiz":            {"hookText": True, "chordLabel": True, "chordSmall": True, "noteLabels": False, "keyBpm": False,
                        "quiz": True, "countdown": False, "roman": False, "commonTones": False, "movement": False, "timeline": False},
    "countdown":       {"hookText": True, "chordLabel": True, "chordSmall": True, "noteLabels": False, "keyBpm": False,
                        "quiz": True, "countdown": True, "roman": False, "commonTones": False, "movement": False, "timeline": False},
    "reveal":          {"hookText": False, "chordLabel": True, "chordSmall": True, "noteLabels": False, "keyBpm": False,
                        "quiz": True, "countdown": False, "roman": False, "commonTones": False, "movement": False, "timeline": False},
    "chord-breakdown": {"hookText": False, "chordLabel": True, "chordSmall": False, "noteLabels": True, "keyBpm": True,
                        "quiz": False, "countdown": False, "roman": True, "commonTones": False, "movement": False, "timeline": True},
    "voice-leading":   {"hookText": False, "chordLabel": True, "chordSmall": False, "noteLabels": True, "keyBpm": True,
                        "quiz": False, "countdown": False, "roman": False, "commonTones": True, "movement": True, "timeline": True},
    "highlight":       {"hookText": False, "chordLabel": True, "chordSmall": False, "noteLabels": True, "keyBpm": True,
                        "quiz": False, "countdown": False, "roman": True, "commonTones": True, "movement": False, "timeline": True,
                        "intervalRoles": True},
    "prompt":          {"hookText": True, "chordLabel": True, "chordSmall": True, "noteLabels": False, "keyBpm": False,
                        "quiz": True, "countdown": False, "roman": False, "commonTones": False, "movement": False, "timeline": False},
    "loop":            {"hookText": True, "chordLabel": True, "chordSmall": True, "noteLabels": False, "keyBpm": False,
                        "quiz": False, "countdown": False, "roman": False, "commonTones": False, "movement": False, "timeline": False},
}
CAMERA = {"hook": 1.0, "prompt": 1.0, "quiz": 1.0, "countdown": 1.0, "reveal": 1.0, "chord-breakdown": 1.0,
          "voice-leading": 1.18, "highlight": 1.12, "loop": 1.0}


def load_format(fmt: str) -> dict:
    return json.loads((CONFIG_DIR / "formats" / f"{fmt}.json").read_text())


def _snap(t: float, candidates: list[float], lo: float | None = None, hi: float | None = None) -> float:
    c = [x for x in candidates if (lo is None or x >= lo - 1e-6) and (hi is None or x <= hi + 1e-6)] or candidates
    return min(c, key=lambda x: abs(x - t))


def _chords_in(music: dict, a: float, b: float) -> list[dict]:
    return [c for c in music["chords"] if c["start"] < b - 1e-6 and c["end"] > a + 1e-6]


def build_storyboard(music: dict, episode: dict, creative: dict) -> dict:
    fmt = load_format(episode["format"])
    mode = creative.get("answerMode", "options")
    if mode != "options":
        if mode not in fmt.get("variants", {}):
            raise ValueError(f"format {episode['format']} has no '{mode}' variant")
        fmt = {**fmt, **fmt["variants"][mode]}
    dur = music["timebase"]["durationSec"]
    key_text = f"{music['key']['tonic']} {music['key']['mode']}"
    starts = sorted({round(c["start"], 6) for c in music["chords"]} | {round(dur, 6)})
    # scene boundaries
    bounds = [0.0]
    rules = fmt["rules"]
    secs = {s["id"]: s for s in music.get("sections") or []}
    # creative.sceneStarts: {scene type: section id or seconds} – e.g. scenes that change exactly
    # where a new layer of an arranged loop comes in
    fixed = {k: (secs[v]["start"] if isinstance(v, str) else float(v)) for k, v in creative.get("sceneStarts", {}).items()}
    for i, sc in enumerate(fmt["scenes"][:-1]):
        target = sc["target"][1] * dur / fmt["targetDurationSec"]
        lo = bounds[-1] + 1.0
        hi = None
        if sc["type"] == "countdown":   # reveal must land inside the allowed window
            lo, hi = max(lo, rules["revealWindowSec"][0]), rules["revealWindowSec"][1]
        nxt = fmt["scenes"][i + 1]["type"]
        bounds.append(_snap(fixed[nxt], starts, lo, hi) if nxt in fixed else _snap(target, starts, lo, hi))
    # the loop scene is the last ~bar: start it at the final chord change or 2.5 s before the end
    bounds.append(round(dur, 6))
    loop_start = max(bounds[-2], dur - 2.0) if "loop" not in fixed else bounds[-2]
    bounds[-2] = loop_start if loop_start < dur else bounds[-2]

    moves = special_moves(music["chords"], key_text)
    scenes = []
    for i, sc in enumerate(fmt["scenes"]):
        a, b = bounds[i], bounds[i + 1]
        if b - a <= 1e-6:
            continue
        chs = _chords_in(music, a, b)
        texts = []
        typ = sc["type"]
        if typ in ("hook", "quiz", "countdown", "loop"):
            texts.append({"role": "hook", "text": creative["hook"], "start": a, "end": b})
        if typ in ("quiz", "countdown", "prompt"):
            texts.append({"role": "question", "text": creative.get("question", ""), "start": a, "end": b})
        if typ == "reveal":
            rv = creative.get("answerReveal", {})
            texts.append({"role": "revealTitle", "text": rv.get("title", ""), "start": a, "end": b})
            texts.append({"role": "revealSubtitle", "text": rv.get("subtitle", ""), "start": a, "end": b})
        if typ == "chord-breakdown":
            for c in chs:
                texts.append({"role": "caption", "text": creative.get("captionsOverride", {}).get(c["id"]) or chord_caption(c, key_text),
                              "start": max(a, c["start"]), "end": min(b, c["end"]), "chordId": c["id"]})
        if typ == "voice-leading":
            all_ch = music["chords"]
            for c in chs:
                idx = all_ch.index(c)
                prev = all_ch[idx - 1] if idx > 0 else (all_ch[-1] if music["timebase"].get("loop") else None)
                if prev is None:
                    continue
                texts.append({"role": "caption", "text": change_caption(prev, c),
                              "start": max(a, c["start"]), "end": min(b, c["end"]), "chordId": c["id"]})
        if typ == "highlight":
            hl = creative.get("highlight", {})
            if hl.get("title"):
                texts.append({"role": "title", "text": hl["title"], "start": a, "end": b})
            idx_in = [music["chords"].index(c) for c in chs]
            # one caption per event type: keep the last occurrence (closest to the build/resolution)
            last_of_type = {}
            for m in moves:
                if m["index"] in idx_in:
                    last_of_type[m["type"]] = m
            for m in sorted(last_of_type.values(), key=lambda m: m["index"]):
                if True:
                    c = music["chords"][m["index"]]
                    texts.append({"role": "caption", "text": m["text"], "start": max(a, c["start"]), "end": min(b, c["end"]),
                                  "chordId": c["id"], "event": m["type"]})
            # chords built note by note are labelled as didactic
            for c in chs:
                if any(n.get("articulation") == "build" and n["chordId"] == c["id"] for n in music["noteEvents"]):
                    texts.append({"role": "badge", "text": "Built note by note (didactic)", "start": max(a, c["start"]),
                                  "end": min(b, c["end"]), "chordId": c["id"]})
        # captions must not overlap each other: keep the later one
        caps = sorted([t for t in texts if t["role"] == "caption"], key=lambda t: t["start"])
        for x, y in zip(caps, caps[1:]):
            if y["start"] < x["end"]:
                x["end"] = y["start"]
        audio_events = [f"{c['start']:.3f}s chord {to_display(c['symbol'])} ({len(c['voicing'])} notes)" for c in chs]
        scenes.append({
            "id": f"scene{len(scenes) + 1:02d}-{typ}",
            "type": typ, "start": round(a, 6), "end": round(b, 6),
            "musicalBasis": " → ".join(to_display(c["symbol"]) for c in chs),
            "chordIds": [c["id"] for c in chs],
            "layout": sc["layout"],
            "overlays": OVERLAYS[typ],
            "texts": texts,
            "camera": {"zoom": CAMERA[typ]},
            "animation": {
                "hook": "visualization already running on frame 0; hook text visible immediately",
                "quiz": "answer cards rise in one by one (spring), 0.15 s apart",
                "prompt": "question fades in under the hook; no answer cards, no countdown, no reveal",
                "countdown": "ring fills one segment per beat; number counts down per beat",
                "reveal": "correct card brightens, others fade to 35%; no sound effect",
                "chord-breakdown": "note labels and chord functions fade in; captions per chord",
                "voice-leading": "zoom into the lines; common-tone rings and semitone movement labels",
                "highlight": "chord built note by note (marked didactic), then resolution",
                "loop": "overlays return to the opening state; timeline is cyclic so frame 0 continues the last frame",
            }[typ],
            "palette": episode.get("mood", "emotional"),
            "transitionIn": "layout morph 0.6 s (eased)" if scenes else "none (frame 0)",
            "retention": sc["retention"],
            "audioEvents": audio_events,
        })
    # creative.layerTitles: {section id: text} – a short title where that section (a new layer of
    # an arranged loop) starts; a scene title that would overlap waits until it has gone
    hold = float(creative.get("layerTitleSec", 2.6))
    for sid, text in (creative.get("layerTitles") or {}).items():
        t0 = secs[sid]["start"]
        sc = next((x for x in scenes if x["start"] <= t0 + 1e-6 < x["end"]), None)
        if sc is None:
            continue
        t1 = round(min(t0 + hold, sc["end"]), 6)
        for x in sc["texts"]:
            if x["role"] == "title" and x["start"] < t1 and x["end"] > t0:
                x["start"] = t1
        sc["texts"] = [x for x in sc["texts"] if not (x["role"] == "title" and x["end"] - x["start"] <= 1e-6)]
        sc["texts"].insert(0, {"role": "title", "text": text, "start": round(t0, 6), "end": t1, "layer": sid})
    quiz = {
        "question": creative.get("question", ""),
        "answerMode": mode,
        "options": [{"label": "ABCD"[i], "text": o["text"], "correct": bool(o["correct"])}
                    for i, o in enumerate(creative.get("options", []) if mode == "options" else [])],
        "difficulty": creative.get("difficulty", episode.get("difficulty", "medium")),
        "revealAt": next((s["start"] for s in scenes if s["type"] == "reveal"), None),
        "countdown": next(({"start": s["start"], "end": s["end"]} for s in scenes if s["type"] == "countdown"), None),
        "melody": False,
        "scoring": False,
    }
    return {"schemaVersion": "1.0.0", "episodeId": episode["id"], "format": episode["format"],
            "musicId": music["id"], "musicRevision": music["revision"], "durationSec": dur,
            "loop": bool(music["timebase"].get("loop")), "scenes": scenes, "quiz": quiz,
            "specialMoves": moves}


def storyboard_markdown(sb: dict) -> str:
    lines = [f"# Storyboard – {sb['episodeId']}", "", f"Format: {sb['format']} · duration {sb['durationSec']:.2f} s · loop {sb['loop']}", ""]
    for s in sb["scenes"]:
        lines += [f"## {s['id']}  ({s['start']:.2f}–{s['end']:.2f} s)", "",
                  f"- Music: {s['musicalBasis']}", f"- Layout: {s['layout']} · camera zoom {s['camera']['zoom']}",
                  f"- Animation: {s['animation']}", f"- Transition in: {s['transitionIn']}",
                  f"- Retention: {s['retention']}", f"- Palette: {s['palette']}",
                  "- Overlays: " + ", ".join(k for k, v in s["overlays"].items() if v)]
        for t in s["texts"]:
            lines.append(f"- Text [{t['role']}] {t['start']:.2f}–{t['end']:.2f}: {t['text']}")
        lines.append("- Audio events: " + "; ".join(s["audioEvents"]))
        lines.append("")
    q = sb["quiz"]
    lines += ["## Quiz", "", f"- Question: {q['question']} (difficulty {q['difficulty']})",
              (f"- Reveal at {q['revealAt']:.2f} s; countdown {q['countdown']}" if q.get("revealAt") is not None
               else f"- Answer mode: {q.get('answerMode', 'options')} – no answer options, no reveal in the video")]
    for o in q["options"]:
        lines.append(f"- {o['label']}: {o['text']}{'  ✓' if o['correct'] else ''}")
    return "\n".join(lines) + "\n"
