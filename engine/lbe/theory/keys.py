"""Keys, diatonic spelling, Roman numerals and harmonic function labels.

The labels are rule-based descriptions. They describe the chord relative to the key;
they do not claim what the songwriter intended.
"""
from __future__ import annotations

from dataclasses import dataclass

from .chords import INTERVALS, Chord, transpose_spelling
from .pitch import LETTERS, Spelling, parse_spelling

MAJOR_SCALE = ("1", "2", "3", "4", "5", "6", "7")
MINOR_SCALE = ("1", "2", "b3", "4", "5", "b6", "b7")  # natural minor
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]

# Keys that conventionally use flats in their signature.
FLAT_MAJOR_TONICS = {"F", "Bb", "Eb", "Ab", "Db", "Gb", "Cb"}
FLAT_MINOR_TONICS = {"D", "G", "C", "F", "Bb", "Eb", "Ab"}

INVERSION_NAMES = {0: "root position", 1: "first inversion", 2: "second inversion",
                   3: "third inversion", "non-chord-bass": "non-chord tone in the bass",
                   "extension-bass": "extension in the bass"}
DOMINANT_FAMILY = {"maj", "dom7", "dom9", "dom7b9", "dom7s9", "dom13", "dom7sus4"}
DIATONIC_TRIAD_NUMERALS = {
    "major": ["I", "ii", "iii", "IV", "V", "vi", "vii°"],
    "minor": ["i", "ii°", "III", "iv", "v", "VI", "VII"],
}

FUNCTION_NAMES = {
    ("major", 0): "tonic", ("major", 1): "supertonic", ("major", 2): "mediant",
    ("major", 3): "subdominant", ("major", 4): "dominant", ("major", 5): "submediant",
    ("major", 6): "leading tone",
    ("minor", 0): "tonic", ("minor", 1): "supertonic", ("minor", 2): "mediant",
    ("minor", 3): "subdominant", ("minor", 4): "dominant", ("minor", 5): "submediant",
    ("minor", 6): "subtonic",
}


@dataclass(frozen=True)
class Key:
    tonic: Spelling
    mode: str  # "major" | "minor"

    @property
    def name(self) -> str:
        return f"{self.tonic.ascii} {self.mode}"

    @property
    def prefers_flats(self) -> bool:
        t = self.tonic.ascii
        return t in (FLAT_MAJOR_TONICS if self.mode == "major" else FLAT_MINOR_TONICS) or "b" in t

    def scale_spellings(self, mode: str | None = None) -> list[Spelling]:
        ivs = MAJOR_SCALE if (mode or self.mode) == "major" else MINOR_SCALE
        return [transpose_spelling(self.tonic, iv) for iv in ivs]

    def scale_pcs(self, mode: str | None = None) -> list[int]:
        return [s.pc for s in self.scale_spellings(mode)]

    def spell_pc(self, pc: int) -> Spelling:
        """Spell a pitch class in this key: diatonic letters first, then the key's
        accidental preference for chromatic notes."""
        for s in self.scale_spellings():
            if s.pc == pc % 12:
                return s
        flats = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
        sharps = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
        return parse_spelling((flats if self.prefers_flats else sharps)[pc % 12])


def parse_key(text: str) -> Key:
    """'C major', 'A minor', 'F# minor', 'Bb', 'Am'."""
    t = text.strip()
    parts = t.split()
    if len(parts) == 2:
        return Key(parse_spelling(parts[0]), "minor" if parts[1].lower().startswith("min") else "major")
    if t.endswith("m") and len(t) <= 3:
        return Key(parse_spelling(t[:-1]), "minor")
    return Key(parse_spelling(t), "major")


def _degree_and_alteration(key: Key, chord: Chord) -> tuple[int, int]:
    """Scale degree (0-6) by letter distance and chromatic alteration relative to the key's
    own scale: the major scale in a major key (so borrowed bVII, bVI, bIII come out as flat
    degrees), the natural minor scale in a minor key (so its own VI, VII and III are plain
    degrees, as in minor-key analysis and Hooktheory's minor mode)."""
    steps = (LETTERS.index(chord.root.letter) - LETTERS.index(key.tonic.letter)) % 7
    scale = MAJOR_SCALE if key.mode == "major" else MINOR_SCALE
    degree_pc = (key.tonic.pc + INTERVALS[scale[steps]][1]) % 12
    alteration = (chord.root.pc - degree_pc + 6) % 12 - 6
    return steps, alteration


def _raised_leading_tone(key: Key, steps: int, alt: int) -> bool:
    """Minor key, root on the raised 7th (harmonic minor's leading tone, e.g. F## in G# minor)."""
    return key.mode == "minor" and steps == 6 and alt == 1


def harmonic_minor_pcs(key: Key) -> list[int]:
    pcs = key.scale_pcs("minor")
    pcs[6] = (pcs[6] + 1) % 12
    return pcs


def roman_numeral(key: Key, chord: Chord) -> str:
    steps, alt = _degree_and_alteration(key, chord)
    numeral = ROMAN[steps]
    fam = chord.quality.family
    if fam in ("minor", "diminished"):
        numeral = numeral.lower()
    # minor-key convention: the raised leading-tone chord is written vii° (not #vii°)
    prefix = "" if _raised_leading_tone(key, steps, alt) else {-2: "bb", -1: "b", 0: "", 1: "#", 2: "##"}[alt]
    q = chord.quality.key
    suffix = {
        "dim": "°", "aug": "+", "hdim7": "ø7", "dim7": "°7", "maj7": "maj7", "dom7": "7",
        "min7": "7", "minmaj7": "(maj7)", "maj6": "6", "min6": "6", "sus2": "sus2", "sus4": "sus4",
        "dom7sus4": "7sus4", "add9": "add9", "madd9": "add9", "dom9": "9", "maj9": "maj9",
        "min9": "9", "dom11": "11", "min11": "11", "dom13": "13", "maj13": "maj13",
        "min13": "13", "six9": "6/9", "aug7": "+7", "dom7b5": "7b5", "dom7b9": "7b9",
        "dom7s9": "7#9", "maj7s11": "maj7#11", "add11": "add11", "power": "5",
    }.get(q, "")
    rn = prefix + numeral + suffix
    return rn


def harmonic_context(key: Key, chord: Chord) -> dict:
    """Describe a chord in a key: Roman numeral, function, diatonic/borrowed status."""
    steps, alt = _degree_and_alteration(key, chord)
    pcs = set(chord.pitch_classes)
    diatonic = pcs <= set(key.scale_pcs())
    # in a minor key, chords of the harmonic minor scale (major V, V7, vii°7 with the raised
    # 7th) belong to the key's own harmony: they are not borrowed from the parallel major
    harmonic_minor = key.mode == "minor" and not diatonic and pcs <= set(harmonic_minor_pcs(key))
    other_mode = "minor" if key.mode == "major" else "major"
    borrowed = (not diatonic) and not harmonic_minor and pcs <= set(key.scale_pcs(other_mode))
    # secondary dominant: major-third dominant-family chord a 5th above a diatonic,
    # non-tonic chord root (e.g. A7 -> Dm in C major = V/ii)
    secondary = None
    if not diatonic and chord.quality.key in DOMINANT_FAMILY:
        target_pc = (chord.root.pc + 5) % 12
        scale = key.scale_pcs()
        if target_pc in scale and target_pc != key.tonic.pc:
            idx = scale.index(target_pc)
            secondary = "V/" + DIATONIC_TRIAD_NUMERALS[key.mode][idx]
    function = FUNCTION_NAMES.get((key.mode, steps), "")
    if _raised_leading_tone(key, steps, alt):
        function = "leading tone"
    elif alt != 0:
        function = "chromatic"
    status = "diatonic" if diatonic else (
        "harmonic minor (raised 7th)" if harmonic_minor else (
            f"borrowed from {key.tonic.ascii} {other_mode}" if borrowed else (
                f"secondary dominant ({secondary})" if secondary else "chromatic")))
    return {
        "roman": roman_numeral(key, chord),
        "function": function,
        "diatonic": diatonic,
        "borrowed": borrowed,
        "borrowedFrom": f"{key.tonic.ascii} {other_mode}" if borrowed else None,
        "secondaryDominant": secondary,
        "status": status,
        "inversionName": INVERSION_NAMES.get(chord.inversion, str(chord.inversion)),
    }


def chord_context(symbol: str, key_text: str) -> dict:
    """harmonic_context for a stored chord symbol and key text ('G# minor'). Display code uses
    this instead of the `function` snapshot stored in music.json, which was written when the
    data was arranged and is not updated when these rules improve."""
    from .chords import parse_chord
    return harmonic_context(parse_key(key_text), parse_chord(symbol))


def roman_display(roman: str) -> str:
    """'bVImaj7' -> '♭VImaj7', '#iv°' -> '♯iv°', 'V7b9' -> 'V7♭9' (on-screen text)."""
    import re
    from .pitch import to_display
    head = re.match(r"^(bb|b|##|#)?", roman).group(0)
    acc = {"bb": "𝄫", "b": "♭", "##": "𝄪", "#": "♯", "": ""}[head]
    return acc + to_display(roman[len(head):])
