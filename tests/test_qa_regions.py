"""The QA label-region choice must match the visual layouts (visual/src/engine/layout.ts)."""
import re
from pathlib import Path

from lbe.qa import SMALL_LABEL_LAYOUTS, label_region_for

ROOT = Path(__file__).resolve().parents[1]


def test_small_label_layouts_match_layout_ts():
    src = (ROOT / "visual" / "src" / "engine" / "layout.ts").read_text()
    scales = {m.group(1): float(m.group(2)) for m in re.finditer(r"^\s*(\w+): \{[^}]*chordScale: ([\d.]+)", src, re.M)}
    assert {"hook", "quiz", "breakdown", "focus"} <= set(scales)
    assert {k for k, v in scales.items() if v < 0.75} == SMALL_LABEL_LAYOUTS


def test_region_uses_layout_before_a_morph():
    m = {"scenes": [{"start": 0.0, "layout": "hook"}, {"start": 3.0, "layout": "quiz"},
                    {"start": 10.0, "layout": "breakdown"}]}
    assert label_region_for(m, 2.0) == 1
    assert label_region_for(m, 10.0) == 1  # morph starts at 10.0: label still small on that frame
    assert label_region_for(m, 12.0) == 0
