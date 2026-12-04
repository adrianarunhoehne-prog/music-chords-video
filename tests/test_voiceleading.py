from collections import defaultdict

from lbe.theory import parse_chord


def _voicing(music, symbol):
    c = next(c for c in music["chords"] if c["symbol"] == symbol)
    return {v["voiceId"]: v["midi"] for v in c["voicing"]}


def test_bass_is_lowest_and_matches_chord_bass(music):
    for c in music["chords"]:
        mids = {v["voiceId"]: v["midi"] for v in c["voicing"]}
        assert mids["bass"] == min(mids.values())
        assert mids["bass"] % 12 == parse_chord(c["symbol"]).bass_pc


def test_every_voicing_contains_the_essential_tones(music):
    for c in music["chords"]:
        ch = parse_chord(c["symbol"])
        pcs = {v["midi"] % 12 for v in c["voicing"]}
        assert set(ch.required_pcs) <= pcs, c["symbol"]


def test_four_upper_voices_and_small_moves(music):
    chords = music["chords"]
    for a, b in zip(chords, chords[1:]):
        va, vb = _voicing(music, a["symbol"]), _voicing(music, b["symbol"])
        uppers = [k for k in va if k != "bass"]
        assert len(uppers) == 4
        for k in uppers:
            assert abs(vb[k] - va[k]) <= 7, (a["symbol"], b["symbol"], k)


def test_common_tones_are_tied_not_restruck(music):
    # Fm6 -> Bb9 shares Ab, C, F (and D? no): every shared upper pitch is held in the same voice
    va, vb = _voicing(music, "Fm6"), _voicing(music, "Bb9")
    held = [k for k in va if k != "bass" and va[k] == vb[k]]
    assert len(held) >= 2
    starts = {(n["voiceId"], n["start"]) for n in music["noteEvents"]}
    bb9 = next(c for c in music["chords"] if c["symbol"] == "Bb9")
    for k in held:
        assert (k, bb9["start"]) not in starts, f"{k} re-attacked a common tone"


def test_bass_restrikes_every_chord(music):
    bass_starts = {round(n["start"], 6) for n in music["noteEvents"] if n["voiceId"] == "bass"}
    for c in music["chords"]:
        if c["voicing"]:
            assert round(c["start"], 6) in bass_starts


def test_one_note_per_voice_at_a_time(music):
    by_voice = defaultdict(list)
    for n in music["noteEvents"]:
        by_voice[n["voiceId"]].append((n["start"], n["end"]))
    for spans in by_voice.values():
        spans.sort()
        for (s0, e0), (s1, _e1) in zip(spans, spans[1:]):
            assert s1 >= e0 - 1e-6
