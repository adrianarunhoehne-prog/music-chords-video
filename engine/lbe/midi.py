"""MIDI export of the approved note events (one track per voice, chord markers, tempo)."""
from __future__ import annotations

from pathlib import Path

import pretty_midi


def export_midi(music: dict, path: str | Path, *, programs: dict[str, int] | None = None) -> Path:
    bpm = music["tempo"]["bpm"]
    pm = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    pm.time_signature_changes.append(pretty_midi.TimeSignature(music["tempo"]["beatsPerBar"], 4, 0.0))
    programs = programs or {}
    for v in music["voices"]:
        prog = programs.get(v["id"], 32 if v["role"] == "bass" else 89)
        inst = pretty_midi.Instrument(program=prog, name=f"{v['id']} ({v['role']})")
        for n in music["noteEvents"]:
            if n["voiceId"] == v["id"]:
                inst.notes.append(pretty_midi.Note(velocity=n["velocity"], pitch=n["midi"],
                                                   start=n["start"], end=n["end"]))
        pm.instruments.append(inst)
    for c in music["chords"]:
        # chord names as MIDI text events (readable in any DAW)
        pm.lyrics.append(pretty_midi.Lyric(c["symbol"], c["start"]))
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    pm.write(str(p))
    return p
