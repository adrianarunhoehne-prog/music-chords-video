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
