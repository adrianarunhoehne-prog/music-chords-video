"""Cross-check scoring: an external chord is only 'high' when the audio supports root, third
and tones; a bass outside the chord is a conflict; no bass evidence stays low."""
from lbe.verification.crosscheck import external_spans, score

N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def ev(bass_cqt, bass_f0, tones, share=0.3):
    tre = [0.05] * 12
    for i, n in enumerate(tones):
        tre[N[n]] = 1.0 - 0.1 * i
    return {"bassCqt": N[bass_cqt] if bass_cqt else None, "bassCqtShare": share,
            "bassF0": N[bass_f0] if bass_f0 else None, "bassF0Share": 0.8, "treble": tre}


def test_high_when_root_third_and_tones_agree():
    assert score("G#m", ev("G#", "G#", ["G#", "D#", "B", "C#"]))["level"] == "high"


def test_wrong_third_is_not_high():
    s = score("G#m", ev("G#", "G#", ["G#", "D#", "C"]))          # C (= B#) instead of B
    assert s["thirdOk"] is False and s["level"] == "medium"


def test_bass_outside_chord_by_both_methods_is_conflict():
    assert score("F#", ev("B", "B", ["A#", "D#", "F#", "B"]))["level"] == "conflict"


def test_unconfirmed_extension_caps_at_medium():
    s = score("Emaj7", ev("E", "E", ["E", "G#", "B", "C", "A", "F"]))   # no D# anywhere near the top
    assert s["extensionsOk"] is False and s["level"] == "medium"


def test_no_bass_evidence_is_low():
    assert score("E", ev(None, None, ["E", "G#", "B"], share=0.0))["level"] == "low"


def test_spans_follow_bar_alignment_and_beat_splits():
    xc = {"alignment": {"appBarMinusExcerptBar": 79},
          "entries": [{"appBar": 80, "chord": "E"},
                      {"appBar": 83, "chord": "G#m", "beats": [{"beat": 1, "chord": "G#m"}, {"beat": 2, "chord": "F#"}]},
                      {"appBar": 118, "chord": None}]}
    sp = external_spans(xc, bpm=120.0, offset=0.0, dur=100.0)          # bar 2 s, beat 0.5 s
    assert [(s["chord"], s["start"], s["end"]) for s in sp] == [("E", 0.0, 2.0), ("G#m", 6.0, 6.5), ("F#", 6.5, 8.0)]


def test_compatible_means_same_root_and_third():
    from lbe.verification.crosscheck import compatible
    assert compatible("E", "Emaj7") and compatible("G#m", "G#m7")
    assert not compatible("E", "C#m7") and not compatible("F#", "D#7") and not compatible("G#m", "G#")


def test_hooktheory_decoding_of_degrees_sevenths_applied_and_rests():
    from lbe.verification.hooktheory import decode
    ch = lambda **k: {"inversion": 0, "applied": 0, "adds": [], "omits": [], "alterations": [], "suspensions": [],
                      "borrowed": "", "pedal": None, "substitutions": [], "isRest": False, "type": 5, **k}
    clip = {"keys": [{"beat": 1, "scale": "minor", "tonic": "G#"}],
            "modern": {"payload": {"keys": [{"startTick": 0, "scale": "minor", "tonic": "G#"}], "chords": [
                ch(root=6, type=7, startTick=0, durationTicks=1920),
                ch(root=1, type=7, startTick=1920, durationTicks=1920),
                ch(root=7, startTick=3840, durationTicks=960),
                ch(root=5, type=7, applied=1, startTick=4800, durationTicks=960),
                ch(root=4, inversion=1, startTick=5760, durationTicks=960),
                ch(root=5, applied=1, isRest=True, startTick=6720, durationTicks=960)]}}}
    d = decode(clip)
    assert [c["symbol"] for c in d["chords"]] == ["Emaj7", "G#m7", "F#", "D#7", "C#m/E", None]
    assert d["chords"][3]["startBeat"] == 10.0 and d["lengthBeats"] == 16.0


def test_reference_cycle_repeats_from_its_start_bar():
    from lbe.verification.crosscheck import reference_spans
    ref = {"id": "tutorial", "firstBeatAtExcerptBar": 1, "repeats": 2}
    dec = {"lengthBeats": 8.0, "chords": [{"startBeat": 0.0, "durationBeats": 4.0, "symbol": "E"},
                                          {"startBeat": 4.0, "durationBeats": 4.0, "symbol": "F#"}]}
    sp, rests = reference_spans(ref, dec, bpm=120.0, offset=0.0, dur=100.0)   # bar 2 s
    assert [(s["chord"], s["start"], s["excerptBar"]) for s in sp] == [("E", 0.0, 1), ("F#", 2.0, 2), ("E", 4.0, 3), ("F#", 6.0, 4)]
    assert rests == []


def test_precedence_records_the_replaced_reference_for_owner_decisions():
    from lbe.verification.crosscheck import apply_precedence
    app = [{"reference": "app", "chord": "G#m", "start": 0.0, "end": 2.0},
           {"reference": "app", "chord": "G#m", "start": 2.0, "end": 4.0}]
    tut = [{"reference": "tutorial", "chord": "G#m", "start": 0.0, "end": 2.0},
           {"reference": "tutorial", "chord": "F#", "start": 2.0, "end": 4.0}]
    out = apply_precedence(app, tut, [])
    assert [s["reference"] for s in out] == ["tutorial", "tutorial"]
    assert out[0]["otherReference"] == ["G#m"] and out[0]["otherReferenceIds"] == ["app"]
    assert out[1]["otherReference"] == ["G#m"]          # differs: the owner decides, no carry-over
