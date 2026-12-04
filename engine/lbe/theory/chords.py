"""Chord symbols: parsing, spelling, pitch classes, inversion and identification.

Chord symbols are stored in ASCII ("Bbmaj7", "F#m7b5", "C/E") and converted to
Unicode only for display (see pitch.to_display).
"""
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass, field

from .pitch import LETTERS, Spelling, parse_spelling, to_display

# interval name -> (letter steps above root, semitones)
INTERVALS: dict[str, tuple[int, int]] = {
    "1": (0, 0), "b2": (1, 1), "2": (1, 2), "#2": (1, 3), "b3": (2, 3), "3": (2, 4),
    "4": (3, 5), "#4": (3, 6), "b5": (4, 6), "5": (4, 7), "#5": (4, 8), "b6": (5, 8),
    "6": (5, 9), "bb7": (6, 9), "b7": (6, 10), "7": (6, 11),
    "b9": (1, 13), "9": (1, 14), "#9": (1, 15), "11": (3, 17), "#11": (3, 18),
    "b13": (5, 20), "13": (5, 21),
}

# Function names used by explanations and the voice-leading cost model.
DEGREE_ROLE = {
    "1": "root", "b3": "third", "3": "third", "2": "sus2", "4": "sus4",
    "b5": "fifth", "5": "fifth", "#5": "fifth", "6": "sixth", "bb7": "seventh",
    "b7": "seventh", "7": "seventh", "b9": "ninth", "9": "ninth", "#9": "ninth",
    "11": "eleventh", "#11": "eleventh", "b13": "thirteenth", "13": "thirteenth",
    "b2": "ninth", "#2": "ninth", "#4": "eleventh", "b6": "thirteenth",
}


@dataclass(frozen=True)
class Quality:
    key: str              # canonical internal key, e.g. "min7"
    suffix: str           # canonical display suffix, e.g. "m7"
    intervals: tuple[str, ...]
    optional: tuple[str, ...] = ()   # tones that may be omitted in a voicing
    family: str = "major"           # major/minor/diminished/augmented/suspended/power
    name: str = ""                  # human-readable English name


QUALITIES: list[Quality] = [
    Quality("maj", "", ("1", "3", "5"), (), "major", "major"),
    Quality("min", "m", ("1", "b3", "5"), (), "minor", "minor"),
    Quality("dim", "dim", ("1", "b3", "b5"), (), "diminished", "diminished"),
    Quality("aug", "aug", ("1", "3", "#5"), (), "augmented", "augmented"),
    Quality("sus2", "sus2", ("1", "2", "5"), (), "suspended", "suspended second"),
    Quality("sus4", "sus4", ("1", "4", "5"), (), "suspended", "suspended fourth"),
    Quality("power", "5", ("1", "5"), (), "power", "power chord"),
    Quality("maj6", "6", ("1", "3", "5", "6"), ("5",), "major", "major sixth"),
    Quality("min6", "m6", ("1", "b3", "5", "6"), ("5",), "minor", "minor sixth"),
    Quality("dom7", "7", ("1", "3", "5", "b7"), ("5",), "major", "dominant seventh"),
    Quality("maj7", "maj7", ("1", "3", "5", "7"), ("5",), "major", "major seventh"),
    Quality("min7", "m7", ("1", "b3", "5", "b7"), ("5",), "minor", "minor seventh"),
    Quality("minmaj7", "m(maj7)", ("1", "b3", "5", "7"), ("5",), "minor", "minor-major seventh"),
    Quality("hdim7", "m7b5", ("1", "b3", "b5", "b7"), (), "diminished", "half-diminished seventh"),
    Quality("dim7", "dim7", ("1", "b3", "b5", "bb7"), (), "diminished", "diminished seventh"),
    Quality("dom7sus4", "7sus4", ("1", "4", "5", "b7"), ("5",), "suspended", "dominant seventh sus4"),
    Quality("aug7", "7#5", ("1", "3", "#5", "b7"), (), "augmented", "augmented seventh"),
    Quality("dom7b5", "7b5", ("1", "3", "b5", "b7"), (), "major", "dominant seventh flat five"),
    Quality("add9", "add9", ("1", "3", "5", "9"), ("5",), "major", "added ninth"),
    Quality("madd9", "madd9", ("1", "b3", "5", "9"), ("5",), "minor", "minor added ninth"),
    Quality("add11", "add11", ("1", "3", "5", "11"), ("5",), "major", "added eleventh"),
    Quality("six9", "6/9", ("1", "3", "5", "6", "9"), ("5",), "major", "six-nine"),
    Quality("dom9", "9", ("1", "3", "5", "b7", "9"), ("5",), "major", "dominant ninth"),
    Quality("maj9", "maj9", ("1", "3", "5", "7", "9"), ("5",), "major", "major ninth"),
    Quality("min9", "m9", ("1", "b3", "5", "b7", "9"), ("5",), "minor", "minor ninth"),
    Quality("dom7b9", "7b9", ("1", "3", "5", "b7", "b9"), ("5",), "major", "dominant seventh flat nine"),
    Quality("dom7s9", "7#9", ("1", "3", "5", "b7", "#9"), ("5",), "major", "dominant seventh sharp nine"),
    Quality("dom11", "11", ("1", "5", "b7", "9", "11"), ("5", "9"), "suspended", "dominant eleventh"),
    Quality("min11", "m11", ("1", "b3", "5", "b7", "9", "11"), ("5", "9"), "minor", "minor eleventh"),
    Quality("maj7s11", "maj7#11", ("1", "3", "5", "7", "#11"), ("5",), "major", "major seventh sharp eleven"),
    Quality("dom13", "13", ("1", "3", "5", "b7", "9", "13"), ("5", "9"), "major", "dominant thirteenth"),
    Quality("maj13", "maj13", ("1", "3", "5", "7", "9", "13"), ("5", "9"), "major", "major thirteenth"),
    Quality("min13", "m13", ("1", "b3", "5", "b7", "9", "13"), ("5", "9"), "minor", "minor thirteenth"),
]
QUALITY_BY_KEY = {q.key: q for q in QUALITIES}

# Accepted suffix aliases -> canonical quality key (longest match wins).
SUFFIX_ALIASES: dict[str, str] = {}
for _q in QUALITIES:
    SUFFIX_ALIASES[_q.suffix] = _q.key
SUFFIX_ALIASES.update({
    "M": "maj", "maj": "maj", "min": "min", "-": "min", "mi": "min",
    "°": "dim", "o": "dim", "+": "aug", "sus": "sus4",
    "M7": "maj7", "Δ": "maj7", "Δ7": "maj7", "ma7": "maj7",
    "min7": "min7", "-7": "min7", "mi7": "min7",
    "mM7": "minmaj7", "mmaj7": "minmaj7", "minmaj7": "minmaj7",
    "ø": "hdim7", "ø7": "hdim7", "m7(b5)": "hdim7", "min7b5": "hdim7",
    "°7": "dim7", "o7": "dim7",
    "7sus": "dom7sus4", "+7": "aug7", "aug7": "aug7",
    "add2": "add9", "madd2": "madd9", "69": "six9", "M9": "maj9", "M13": "maj13",
    "min9": "min9", "min6": "min6", "maj6": "maj6",
})

_SYMBOL_RE = re.compile(r"^([A-G](?:##|bb|#|b|♯|♭)?)(.*?)(?:/([A-G](?:##|bb|#|b|♯|♭)?))?$")


def transpose_spelling(root: Spelling, interval: str) -> Spelling:
    steps, semis = INTERVALS[interval]
    letter = LETTERS[(LETTERS.index(root.letter) + steps) % 7]
    target_pc = (root.pc + semis) % 12
    natural_pc = parse_spelling(letter).pc
    acc = (target_pc - natural_pc + 6) % 12 - 6
    if abs(acc) > 2:
        raise ValueError(f"cannot spell {interval} above {root.ascii}")
    return Spelling(letter, acc)


@dataclass(frozen=True)
class ChordTone:
    interval: str
    role: str
    spelling: Spelling

    @property
    def pc(self) -> int:
        return self.spelling.pc


@dataclass(frozen=True)
class Chord:
    root: Spelling
    quality: Quality
    bass: Spelling | None = None
    tones: tuple[ChordTone, ...] = field(default=(), compare=False)

    @property
    def symbol(self) -> str:
        s = self.root.ascii + self.quality.suffix
        if self.bass is not None and self.bass.pc != self.root.pc:
            s += "/" + self.bass.ascii
        return s

    @property
    def display(self) -> str:
        return to_display(self.symbol)

    @property
    def pitch_classes(self) -> list[int]:
        return [t.pc for t in self.tones]

    @property
    def bass_pc(self) -> int:
        return (self.bass or self.root).pc

    @property
    def bass_spelling(self) -> Spelling:
        return self.bass or self.root

    def tone_for_pc(self, pc: int) -> ChordTone | None:
        for t in self.tones:
            if t.pc == pc % 12:
                return t
        return None

    @property
    def inversion(self) -> int | str:
        """0 = root position, 1 = first inversion (3rd in bass), 2 = second, 3 = third.

        Returns "non-chord-bass" when the bass is not a chord tone (e.g. C/D).
        """
        if self.bass is None or self.bass.pc == self.root.pc:
            return 0
        tone = self.tone_for_pc(self.bass.pc)
        if tone is None:
            return "non-chord-bass"
        order = {"third": 1, "sus2": 1, "sus4": 1, "fifth": 2, "seventh": 3, "sixth": 3}
        return order.get(tone.role, "extension-bass")

    @property
    def required_pcs(self) -> list[int]:
        return [t.pc for t in self.tones if t.interval not in self.quality.optional]

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol,
            "display": self.display,
            "root": self.root.ascii,
            "bass": self.bass_spelling.ascii,
            "quality": self.quality.key,
            "qualityName": self.quality.name,
            "inversion": self.inversion,
            "pitchClasses": self.pitch_classes,
            "tones": [{"interval": t.interval, "role": t.role, "name": t.spelling.ascii}
                      for t in self.tones],
        }


def make_chord(root: str | Spelling, quality_key: str, bass: str | Spelling | None = None) -> Chord:
    r = parse_spelling(root) if isinstance(root, str) else root
    q = QUALITY_BY_KEY[quality_key]
    b = parse_spelling(bass) if isinstance(bass, str) else bass
    tones = tuple(ChordTone(iv, DEGREE_ROLE[iv], transpose_spelling(r, iv)) for iv in q.intervals)
    return Chord(r, q, b, tones)


def parse_chord(symbol: str) -> Chord:
    """Parse 'Am7', 'Bbmaj7', 'F#m7b5', 'G7sus4', 'C/E', 'Dm9', 'C6/9'."""
    s = symbol.strip().replace("♯", "#").replace("♭", "b")
    # 6/9 contains a slash that is not a bass note
    s_norm = s.replace("6/9", "69")
    m = _SYMBOL_RE.match(s_norm)
    if not m:
        raise ValueError(f"invalid chord symbol: {symbol!r}")
    root, suffix, bass = m.group(1), m.group(2), m.group(3)
    if suffix not in SUFFIX_ALIASES:
        raise ValueError(f"unknown chord quality {suffix!r} in {symbol!r}")
    return make_chord(root, SUFFIX_ALIASES[suffix], bass)


def common_pitch_classes(a: Chord, b: Chord) -> list[int]:
    return sorted(set(a.pitch_classes) & set(b.pitch_classes))


def identify(pcs: set[int] | list[int], bass_pc: int | None = None,
             prefer_flats: bool = False, limit: int = 5) -> list[dict]:
    """Rank chord names that explain a set of pitch classes.

    Score: +1 for each explained pc, -1.2 for each extra pc present, -0.6 for each
    missing required chord tone, -0.25 for missing optional tones, small bonus if the
    root equals the bass. Purely descriptive; it never adds notes that are not there.
    """
    pcs = {p % 12 for p in pcs}
    results = []
    names = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"] if prefer_flats else \
            ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
    for root_pc, q in itertools.product(range(12), QUALITIES):
        chord_pcs = {(root_pc + INTERVALS[iv][1]) % 12 for iv in q.intervals}
        req = {(root_pc + INTERVALS[iv][1]) % 12 for iv in q.intervals if iv not in q.optional}
        opt = chord_pcs - req
        explained = len(pcs & chord_pcs)
        extra = len(pcs - chord_pcs)
        missing_req = len(req - pcs)
        missing_opt = len(opt - pcs)
        score = explained - 1.2 * extra - 0.6 * missing_req - 0.25 * missing_opt
        if bass_pc is not None and bass_pc % 12 == root_pc:
            score += 0.3
        score -= 0.02 * len(q.intervals)  # prefer simpler names on ties
        bass = None
        if bass_pc is not None and bass_pc % 12 != root_pc:
            bass = names[bass_pc % 12]
        try:
            ch = make_chord(names[root_pc], q.key, bass)
        except ValueError:
            continue
        results.append({"symbol": ch.symbol, "score": round(score, 3), "extra": extra,
                        "missingRequired": missing_req})
    results.sort(key=lambda r: -r["score"])
    return results[:limit]
