"""Render manifest: the single JSON object the Remotion composition receives.

It merges approved music data, storyboard, brand rules, palette, safe zone and render
preset. All display strings (chord symbols with ♭/♯, note names, Roman numerals) are
computed here from music.json so the renderer contains no song data and no theory code.
"""
from __future__ import annotations

import json
import math

from ..paths import CONFIG_DIR
from ..theory import chord_context, roman_display, to_display

INTERVAL_DISPLAY = {"1": "R", "b2": "♭2", "2": "2", "#2": "♯2", "b3": "♭3", "3": "3", "4": "4", "#4": "♯4",
                    "b5": "♭5", "5": "5", "#5": "♯5", "b6": "♭6", "6": "6", "bb7": "°7", "b7": "♭7", "7": "7",
                    "b9": "♭9", "9": "9", "#9": "♯9", "11": "11", "#11": "♯11", "b13": "♭13", "13": "13"}


def _frames(dur: float, fps: int) -> int:
    """Frame count covering the audio. Durations are stored with 6 decimals, so
    66.666667 s * 60 = 4000.00002 must count as 4000 frames, not 4001."""
    x = dur * fps
    return int(round(x)) if abs(x - round(x)) < 1e-3 else int(math.ceil(x))


def _cfg(*parts: str) -> dict:
    return json.loads(CONFIG_DIR.joinpath(*parts).read_text())


def _function_line(fn: dict, key_name: str) -> tuple[str, bool]:
    """'VImaj7 · submediant'. The Roman numeral comes first; the renderer keeps its letter case
    (i7 vs I7) and sets only the words after ' · ' in capitals."""
    roman = roman_display(fn.get("roman", ""))
    if fn.get("borrowed"):
        return f"{roman} · borrowed from {to_display(fn['borrowedFrom'])}", True
    if fn.get("secondaryDominant"):
        return f"{roman} · secondary dominant", True
    f = fn.get("function", "")
    return (f"{roman} · {f}" if f else roman), False


def build_manifest(music: dict, storyboard: dict, episode: dict, *, preset: str = "preview") -> dict:
    brand = _cfg("brand", "brand.json")
    palettes = _cfg("palettes", "moods.json")["palettes"]
    safe = _cfg("platforms", "safe-zones.json")["master"]
    rp = _cfg("rendering", "presets.json")["presets"][preset]
    pal = palettes[episode.get("mood", "emotional")]
    dur = music["timebase"]["durationSec"]
    fps = rp["fps"]
    key_name = f"{to_display(music['key']['tonic'])} {music['key']['mode']}"
    key_text = f"{music['key']['tonic']} {music['key']['mode']}"

    tones_by_chord = {}
    chords = []
    for c in music["chords"]:
        iv_of_pc = {}
        for t in c.get("tones", []):
            from ..theory import parse_spelling
            iv_of_pc[parse_spelling(t["name"]).pc] = t["interval"]
        tones_by_chord[c["id"]] = iv_of_pc
        # derived from the approved key + chord symbol with the current theory rules (the stored
        # `function` is a snapshot from arrangement time); music.json itself is not changed
        line, accent = _function_line(chord_context(c["symbol"], key_text), key_name)
        chords.append({
            "id": c["id"], "start": c["start"], "end": c["end"], "symbol": c["symbol"],
            "display": to_display(c["symbol"]), "functionLine": line, "functionAccent": accent,
            "bassDisplay": to_display(c["bass"]), "isSlash": "/" in c["symbol"],
            "inversionName": chord_context(c["symbol"], key_text)["inversionName"],
            "classification": c["classification"],
            "voicing": [{"voiceId": v["voiceId"], "midi": v["midi"], "display": v.get("display", to_display(v["name"])),
                         "interval": INTERVAL_DISPLAY.get(iv_of_pc.get(v["midi"] % 12, ""), ""),
                         "commonTone": v.get("commonTone", False), "movement": v.get("movement")}
                        for v in c.get("voicing", [])],
        })
    notes = []
    for n in music["noteEvents"]:
        iv = tones_by_chord.get(n.get("chordId"), {}).get(n["midi"] % 12, "")
        notes.append({"id": n["id"], "voiceId": n["voiceId"], "start": n["start"], "end": n["end"], "midi": n["midi"],
                      "display": n.get("display", to_display(n["name"])), "velocity": n["velocity"],
                      "articulation": n.get("articulation", "sustain"), "chordId": n.get("chordId"),
                      "tied": bool(n.get("tiedFromPrevious", False)),
                      "interval": INTERVAL_DISPLAY.get(iv, "")})
    voices = []
    for v in music["voices"]:
        color = pal["bass"] if v["role"] == "bass" else pal["voices"][v.get("colorIndex", 0) % len(pal["voices"])]
        voices.append({"id": v["id"], "role": v["role"], "label": v.get("label", v["id"]), "color": color})
    bpm = music["tempo"]["bpm"]
    spb = 60.0 / bpm
    off = music["tempo"].get("offsetSec", 0.0)
    n_beats = int(math.floor((dur - off) / spb + 1e-6)) + 1
    beats = [round(off + i * spb, 6) for i in range(n_beats) if off + i * spb <= dur + 1e-6]
    bpb = music["tempo"]["beatsPerBar"]
    bars = beats[::bpb]
    midis = [n["midi"] for n in music["noteEvents"]]
    bass_ids = {v["id"] for v in music["voices"] if v["role"] == "bass"}
    bass_m = [n["midi"] for n in music["noteEvents"] if n["voiceId"] in bass_ids]
    upper_m = [n["midi"] for n in music["noteEvents"] if n["voiceId"] not in bass_ids]
    return {
        "version": "1.0.0",
        "episodeId": episode["id"],
        "internalTest": bool(episode.get("internalTest")),
        "preset": preset,
        "fps": fps, "width": rp["width"], "height": rp["height"],
        "durationSec": dur, "durationInFrames": _frames(dur, fps),
        "loop": bool(music["timebase"].get("loop")),
        "brand": {"name": brand["name"], "colors": brand["colors"]},
        "palette": {"id": episode.get("mood", "emotional"), **pal},
        "safeZone": safe,
        "music": {
            "bpm": bpm, "beatsPerBar": bpb, "keyDisplay": key_name,
            "voices": voices, "chords": chords, "notes": notes, "beats": beats, "bars": bars,
            "pitchRange": {"min": min(midis), "max": max(midis),
                           "bassMax": max(bass_m) if bass_m else None, "upperMin": min(upper_m) if upper_m else None},
        },
        "scenes": storyboard["scenes"],
        "quiz": storyboard["quiz"],
    }
