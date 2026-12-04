"""Pitch names, MIDI numbers and enharmonic spelling.

Convention: scientific pitch notation, middle C = C4 = MIDI 60, A4 = 440 Hz.
Internal (ASCII) spelling uses '#' and 'b'; display spelling uses '♯' and '♭'.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

LETTERS = "CDEFGAB"
LETTER_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
ACCIDENTAL_VALUE = {"": 0, "#": 1, "##": 2, "x": 2, "b": -1, "bb": -2,
                    "♯": 1, "♭": -1, "𝄪": 2, "𝄫": -2}

_NOTE_RE = re.compile(r"^([A-Ga-g])(##|bb|#|b|x|♯|♭|𝄪|𝄫)?(-?\d+)?$")


@dataclass(frozen=True)
class Spelling:
    """A spelled pitch class: letter + accidental (e.g. Bb, F#, E)."""

    letter: str
    accidental: int  # -2..2

    @property
    def pc(self) -> int:
        return (LETTER_PC[self.letter] + self.accidental) % 12

    @property
    def ascii(self) -> str:
        return self.letter + {0: "", 1: "#", 2: "##", -1: "b", -2: "bb"}[self.accidental]

    @property
    def display(self) -> str:
        return self.letter + {0: "", 1: "♯", 2: "𝄪", -1: "♭", -2: "𝄫"}[self.accidental]

    def __str__(self) -> str:  # pragma: no cover - convenience
        return self.ascii


def parse_spelling(name: str) -> Spelling:
    m = _NOTE_RE.match(name.strip())
    if not m:
        raise ValueError(f"invalid note name: {name!r}")
    letter = m.group(1).upper()
    acc = ACCIDENTAL_VALUE[m.group(2) or ""]
    return Spelling(letter, acc)


def parse_note(name: str) -> int:
    """'C4' -> 60, 'Bb3' -> 58, 'B#3' -> 60 (octave belongs to the letter)."""
    m = _NOTE_RE.match(name.strip())
    if not m or m.group(3) is None:
        raise ValueError(f"note name needs an octave: {name!r}")
    sp = parse_spelling(m.group(1) + (m.group(2) or ""))
    octave = int(m.group(3))
    return (octave + 1) * 12 + LETTER_PC[sp.letter] + sp.accidental


def octave_of(midi: int, spelling: Spelling) -> int:
    """Octave number for a MIDI pitch written with the given spelling.

    B#3 is MIDI 60 (sounds like C4) and Cb4 is MIDI 59: the octave follows the letter.
    """
    natural = midi - spelling.accidental
    return natural // 12 - 1


def midi_to_name(midi: int, spelling: Spelling | None = None, *, display: bool = False,
                 prefer_flats: bool = False) -> str:
    if spelling is None:
        spelling = default_spelling(midi % 12, prefer_flats=prefer_flats)
    if spelling.pc != midi % 12:
        raise ValueError(f"spelling {spelling.ascii} does not match MIDI {midi}")
    name = spelling.display if display else spelling.ascii
    return f"{name}{octave_of(midi, spelling)}"


_SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def default_spelling(pc: int, *, prefer_flats: bool = False) -> Spelling:
    return parse_spelling((_FLAT_NAMES if prefer_flats else _SHARP_NAMES)[pc % 12])


def midi_to_hz(midi: float, a4: float = 440.0) -> float:
    return a4 * 2.0 ** ((midi - 69) / 12.0)


def to_display(text: str) -> str:
    """Convert ASCII accidentals in a chord or note string to Unicode for on-screen text.

    Only accidentals directly following a note letter, or written as b5/#5/b9/#9/#11/b13
    alterations, are converted. 'sus', 'dim', 'add' etc. stay untouched.
    """
    out = re.sub(r"([A-G])bb", r"\1𝄫", text)
    out = re.sub(r"([A-G])b", r"\1♭", out)
    out = re.sub(r"([A-G])#", r"\1♯", out)
    out = re.sub(r"(?<![A-Za-z])b(5|6|9|13)", r"♭\1", out)
    out = re.sub(r"(?<=[\d)])b(5|6|9|13)", r"♭\1", out)
    out = re.sub(r"#(5|9|11)", r"♯\1", out)
    return out
