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
