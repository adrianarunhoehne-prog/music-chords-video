import copy
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEST_EP = ROOT / "episodes" / "test-backdoor-loop"


@pytest.fixture(scope="session")
def progression():
    return json.loads((TEST_EP / "progression.json").read_text())


@pytest.fixture(scope="session")
def music_built(progression):
    from lbe.arrangement import build_from_progression
    return build_from_progression(progression)


@pytest.fixture
def music(music_built):
    return copy.deepcopy(music_built)
