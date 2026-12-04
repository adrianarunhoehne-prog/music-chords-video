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
