"""Bar-plan arrangement: bar ranges of the analysed excerpt played in order as the loop."""
import pytest

from lbe.arrangement import arrange_bars, bar_sources, build_from_progression, parse_bar_plan


def excerpt(bars=8, bpm=120.0):
    spec = {"id": "t", "title": "t", "kind": "test", "bpm": bpm, "beatsPerBar": 4, "key": "C major",
            "progression": [{"symbol": s, "beats": 4} for s in (["C", "Am", "F", "G"] * 4)[:bars]],
            "form": [{"label": "x", "slice": [0, bars]}], "loop": False}
    return build_from_progression(spec)


def test_parse_bar_plan():
    assert parse_bar_plan("18-33, 18-33,34-37") == [(18, 33), (18, 33), (34, 37)]
    with pytest.raises(ValueError):
        parse_bar_plan("5-3")


def test_bar_plan_copies_chords_and_records_sources():
    m = excerpt()                                     # 8 bars of 2 s
    out = arrange_bars(m, [(3, 4), (1, 8), (3, 8)], lo=10, hi=40)
    assert out["timebase"]["durationSec"] == 32.0 and out["timebase"]["loop"]
    assert [c["symbol"] for c in out["chords"][:3]] == ["F", "G", "C"]
    assert out["sections"][1]["sourceStart"] == 0.0 and out["sections"][1]["start"] == 4.0
    src = bar_sources(out)
    assert [b["sourceBar"] for b in src[:4]] == [3, 4, 1, 2] and src[2]["sourceStart"] == 0.0


def test_bar_plan_outside_length_window_is_refused():
    with pytest.raises(ValueError):
        arrange_bars(excerpt(), [(1, 8)], lo=61, hi=70)
