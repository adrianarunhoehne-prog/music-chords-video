"""Analysed excerpt -> 61–70 s seamless loop (lbe arrange)."""
import pytest

from lbe.arrangement import Segment, arrange_loop, build_from_segments, loop_repeats
from lbe.data import validate_music


def _excerpt(bar_sec: float, symbols=("Am", "F", "C", "G")) -> dict:
    segs = [Segment(symbol=s, start=i * bar_sec, end=(i + 1) * bar_sec, classification="detected_chord",
                    confidence={"level": "medium", "basis": "test", "score": 0.05, "calibrated": False},
                    verification={"status": "needs_review"}) for i, s in enumerate(symbols)]
    meta = {"id": "t-excerpt", "title": "t", "kind": "song", "key": "A minor", "bpm": 72, "beatsPerBar": 4,
            "durationSec": len(symbols) * bar_sec, "source": {"type": "audio", "file": "source/x.wav"},
            "sections": [{"id": "s1", "label": "chorus", "start": 0.0, "end": len(symbols) * bar_sec}]}
    return build_from_segments(segs, meta=meta, loop=False)


def test_repeat_count_closest_to_66_inside_window():
    assert loop_repeats(13.333333) == 5      # 66.67 s
    assert loop_repeats(26.666667) is None   # 53.3 or 80 s: nothing fits
    assert loop_repeats(33.0) == 2


def test_arranged_loop_keeps_chords_and_evidence():
    ex = _excerpt(60 / 72 * 4)               # 4 bars at 72 BPM = 13.333 s
    m = arrange_loop(ex)
    validate_music(m)
    assert m["timebase"]["loop"] is True
    assert abs(m["timebase"]["durationSec"] - 66.666667) < 1e-3
    assert [c["symbol"] for c in m["chords"]] == [c["symbol"] for c in ex["chords"]] * 5
    assert all(c["classification"] == "detected_chord" and c["verification"]["status"] == "needs_review"
               and c["confidence"]["calibrated"] is False for c in m["chords"])
    assert m["revision"] == ex["revision"] + 1 and m["history"][-1]["author"] == "lbe.arrange"


def test_excerpt_that_cannot_fit_is_refused_with_options():
    with pytest.raises(ValueError, match="Excerpt lengths that fit"):
        arrange_loop(_excerpt(60 / 72 * 4, symbols=("Am", "F", "C", "G", "Am", "F", "C", "G")))


def test_loop_is_not_arranged_twice():
    with pytest.raises(ValueError, match="already a loop"):
        arrange_loop(arrange_loop(_excerpt(60 / 72 * 4)))
