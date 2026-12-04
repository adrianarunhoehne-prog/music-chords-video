import math

from lbe.qa import TIME_EPS, first_frame_at_or_after
from lbe.render.manifest import _frames


def test_frame_aligned_event_stored_with_6_decimals_is_not_late():
    # 20/3 s is exactly frame 200 at 30 fps and frame 400 at 60 fps, stored as 6.666667
    assert first_frame_at_or_after(6.666667, 30) == 200
    assert first_frame_at_or_after(6.666667, 60) == 400


def test_events_between_frames_show_on_next_frame():
    assert first_frame_at_or_after(1.01, 30) == 31
    assert first_frame_at_or_after(0.0, 60) == 0


def test_max_lag_is_one_frame():
    for fps in (30, 60):
        for i in range(500):
            t = i * 0.0137
            f = first_frame_at_or_after(t, fps)
            assert -TIME_EPS <= f / fps - t < 1 / fps + 1e-9


def test_frame_count_of_66_666667_seconds():
    assert _frames(66.666667, 60) == 4000
    assert _frames(66.666667, 30) == 2000
    assert _frames(66.0, 60) == 3960
    assert _frames(66.01, 60) == math.ceil(66.01 * 60)


def test_audio_sample_positions_follow_note_times(music):
    sr = 48000
    for n in music["noteEvents"][:20]:
        assert round(n["start"] * sr) == round(round(n["start"], 6) * sr)
