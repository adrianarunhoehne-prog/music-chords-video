import pytest

from lbe.theory import identify, parse_chord, parse_key, parse_note, to_display
from lbe.theory.keys import harmonic_context


def test_parse_note_c4_is_60():
    assert parse_note("C4") == 60
    assert parse_note("Bb4") == 70
    assert parse_note("F#3") == 54


@pytest.mark.parametrize("raw,shown", [("Bb9", "B♭9"), ("F#m7b5", "F♯m7♭5"), ("Ebmaj7", "E♭maj7"), ("C7#9", "C7♯9"), ("Bbb", "B𝄫")])
def test_display_accidentals(raw, shown):
    assert to_display(raw) == shown


@pytest.mark.parametrize("sym,pcs", [("Cmaj7", {0, 4, 7, 11}), ("Am7", {9, 0, 4, 7}), ("Fm6", {5, 8, 0, 2}),
                                     ("Bb9", {10, 2, 5, 8, 0}), ("G7sus4", {7, 0, 2, 5}), ("C6/9", {0, 4, 7, 9, 2})])
def test_chord_pitch_classes(sym, pcs):
    assert set(parse_chord(sym).pitch_classes) == pcs


def test_slash_chord_bass():
    c = parse_chord("C/E")
    assert c.bass_pc == 4 and c.root.pc == 0


def test_identify_inversion():
    best = identify({0, 4, 7}, bass_pc=4)[0]
    assert best["symbol"] == "C/E"


def test_borrowed_chords_in_c_major():
    key = parse_key("C major")
    iv = harmonic_context(key, parse_chord("Fm6"))
    b7 = harmonic_context(key, parse_chord("Bb9"))
    assert iv["borrowed"] and iv["roman"].startswith("iv")
    assert b7["borrowed"] and b7["roman"].startswith("bVII")
    assert not harmonic_context(key, parse_chord("Dm9"))["borrowed"]


def test_secondary_dominant():
    ctx = harmonic_context(parse_key("C major"), parse_chord("E7"))
    assert ctx["secondaryDominant"]


def test_minor_key_numerals_and_functions():
    """Minor keys are analysed against natural minor (VI, VII, III are the key's own chords),
    the harmonic-minor V7 is not 'borrowed', and roman numerals keep their case."""
    from lbe.theory import chord_context, roman_display
    ctx = {s: chord_context(s, "G# minor") for s in ("Emaj7", "G#m7", "F#", "C#m7", "D#7", "F##dim7")}
    assert [ctx[s]["roman"] for s in ctx] == ["VImaj7", "i7", "VII", "iv7", "V7", "vii°7"]
    assert [ctx[s]["function"] for s in ctx] == ["submediant", "tonic", "subtonic", "subdominant", "dominant", "leading tone"]
    assert not ctx["D#7"]["borrowed"] and ctx["D#7"]["status"].startswith("harmonic minor")
    assert all(ctx[s]["diatonic"] for s in ("Emaj7", "G#m7", "F#", "C#m7"))
    assert roman_display("bVII9") == "♭VII9" and roman_display("V7b9") == "V7♭9"
