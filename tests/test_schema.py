import json

import pytest

from lbe.data import ValidationError, read_json, schema_errors, validate_music

from conftest import TEST_EP


def test_committed_test_music_is_valid():
    assert validate_music(read_json(TEST_EP / "music.json")) == []


def test_build_is_deterministic(music):
    committed = read_json(TEST_EP / "music.json")
    music["history"] = committed["history"]
    assert json.dumps(music, sort_keys=True) == json.dumps(committed, sort_keys=True)


def test_calibrated_confidence_is_rejected(music):
    music["chords"][0]["confidence"]["calibrated"] = True
    assert schema_errors(music, "music-data")


def test_unknown_classification_is_rejected(music):
    music["chords"][0]["classification"] = "probably_right"
    assert schema_errors(music, "music-data")


def test_overlapping_chords_are_rejected(music):
    music["chords"][1]["start"] = music["chords"][0]["start"] + 0.5
    with pytest.raises(ValidationError):
        validate_music(music)


def test_wrong_bass_is_rejected(music):
    c = next(c for c in music["chords"] if c["symbol"] == "C/E")
    c["bass"] = "G"
    with pytest.raises(ValidationError):
        validate_music(music)


def test_two_notes_in_one_voice_at_once_is_rejected(music):
    n = dict(music["noteEvents"][0])
    n["id"] = "dup"
    music["noteEvents"].append(n)  # same voice, same time span
    with pytest.raises(ValidationError, match="one voice = one note"):
        validate_music(music)
