import copy

import pytest

from lbe.quiz import validate_quiz
from lbe.data import read_json

from conftest import TEST_EP


@pytest.fixture
def quiz():
    return copy.deepcopy(read_json(TEST_EP / "storyboard.json")["quiz"])


def test_test_episode_quiz_is_valid(quiz):
    errors, _ = validate_quiz(quiz, music=read_json(TEST_EP / "music.json"))
    assert errors == []


def test_two_correct_answers_rejected(quiz):
    quiz["options"][1]["correct"] = True
    assert validate_quiz(quiz)[0]


def test_five_options_rejected(quiz):
    quiz["options"].append({"text": "Test Loop E", "correct": False})
    assert validate_quiz(quiz)[0]


@pytest.mark.parametrize("q", ["Only 3% can name this song", "Tap the right answer", "Comment your score"])
def test_banned_phrasing_rejected(quiz, q):
    quiz["question"] = q
    assert validate_quiz(quiz)[0]


def test_melody_and_scoring_flags(quiz):
    assert quiz.get("melody") is False and quiz.get("scoring") is False


def test_comment_mode_has_no_options_and_no_reveal():
    q = {"answerMode": "comments", "question": "Which song is it? Guess in the comments.", "options": [],
         "revealAt": None, "difficulty": "medium", "melody": False, "scoring": False}
    assert validate_quiz(q)[0] == []
    assert validate_quiz({**q, "options": [{"label": "A", "text": "Song", "correct": True}]})[0]
    assert validate_quiz({**q, "revealAt": 14.0})[0]


def test_comment_mode_storyboard_never_names_the_song():
    import json
    from lbe.arrangement import build_from_progression
    from lbe.storyboard import build_storyboard
    spec = {"id": "t", "title": "Secret Title", "kind": "test", "bpm": 120.0, "beatsPerBar": 4, "key": "C major",
            "progression": [{"symbol": s, "beats": 4} for s in ["C", "Am", "F", "G"] * 8],
            "form": [{"label": "x", "slice": [0, 32]}], "loop": True}
    music = build_from_progression(spec)
    creative = {"answerMode": "comments", "hook": "Name this hit without the melody.",
                "question": "Which song is it? Guess in the comments.", "difficulty": "medium",
                "options": [{"text": "Secret Title", "correct": True}], "answerReveal": {"title": "Secret Title"}}
    sb = build_storyboard(music, {"id": "t", "format": "guess-the-song"}, creative)
    assert not any(s["type"] in ("quiz", "countdown", "reveal") for s in sb["scenes"])
    assert sb["quiz"]["options"] == [] and sb["quiz"]["revealAt"] is None
    assert "Secret Title" not in json.dumps(sb["scenes"])


def test_scene_starts_and_layer_titles_follow_the_sections():
    from lbe.arrangement import build_from_progression
    from lbe.storyboard import build_storyboard
    spec = {"id": "t", "title": "T", "kind": "test", "bpm": 120.0, "beatsPerBar": 4, "key": "C major",
            "progression": [{"symbol": s, "beats": 4} for s in ["C", "Am", "F", "G"] * 8],
            "form": [{"label": "x", "slice": [0, 32]}], "loop": True}
    music = build_from_progression(spec)
    dur = music["timebase"]["durationSec"]                      # 32 bars x 2 s = 64 s
    music["sections"] = [{"id": f"s{i + 1}", "label": f"pass {i + 1}", "start": i * 16.0, "end": (i + 1) * 16.0}
                         for i in range(4)]
    creative = {"answerMode": "comments", "hook": "How many layers until you know the song?",
                "question": "Which song is it? Guess in the comments.", "difficulty": "medium", "options": [],
                "highlight": {"title": "The loop", "chords": ["F", "G"]},
                "sceneStarts": {"chord-breakdown": "s2", "voice-leading": "s3", "highlight": "s4", "loop": dur - 2.0},
                "layerTitles": {"s2": "+ layer two", "s4": "+ layer four"}, "layerTitleSec": 2.5}
    sb = build_storyboard(music, {"id": "t", "format": "guess-the-song"}, creative)
    starts = {s["type"]: s["start"] for s in sb["scenes"]}
    assert (starts["chord-breakdown"], starts["voice-leading"], starts["highlight"], starts["loop"]) == (16.0, 32.0, 48.0, dur - 2.0)
    hl = next(s for s in sb["scenes"] if s["type"] == "highlight")
    titles = [(t["text"], t["start"], t["end"]) for t in hl["texts"] if t["role"] == "title"]
    assert titles == [("+ layer four", 48.0, 50.5), ("The loop", 50.5, dur - 2.0)]   # scene title waits
    br = next(s for s in sb["scenes"] if s["type"] == "chord-breakdown")
    assert [t["text"] for t in br["texts"] if t["role"] == "title"] == ["+ layer two"]
