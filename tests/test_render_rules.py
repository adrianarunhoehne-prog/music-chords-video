import pytest

from lbe.data import read_json
from lbe.render import ApprovalError, check_approvals
from lbe.render.manifest import build_manifest

from conftest import TEST_EP


def test_real_episode_needs_analysis_approval(tmp_path):
    music = tmp_path / "music.json"
    music.write_text("{}")
    ep = {"internalTest": False, "status": {"analysisApproval": {"approved": False}}}
    with pytest.raises(ApprovalError):
        check_approvals(ep, music, "preview")


def test_changed_music_invalidates_approval(tmp_path):
    music = tmp_path / "music.json"
    music.write_text("{}")
    ep = {"internalTest": False, "status": {"analysisApproval": {"approved": True, "musicSha256": "0" * 64}}}
    with pytest.raises(ApprovalError):
        check_approvals(ep, music, "preview")


def test_final_needs_preview_approval(tmp_path):
    from lbe.data import sha256_file
    music = tmp_path / "music.json"
    music.write_text("{}")
    ep = {"internalTest": False, "status": {"analysisApproval": {"approved": True, "musicSha256": sha256_file(music)},
                                            "previewApproval": {"approved": False}}}
    check_approvals(ep, music, "preview")
    with pytest.raises(ApprovalError):
        check_approvals(ep, music, "final")


def test_safe_zone_and_manifest_basics():
    man = build_manifest(read_json(TEST_EP / "music.json"), read_json(TEST_EP / "storyboard.json"),
                         read_json(TEST_EP / "episode.json"), preset="final")
    sz = man["safeZone"]
    assert (sz["top"], sz["bottom"], sz["left"], sz["right"]) == (230, 400, 64, 140)
    assert man["width"] == 1080 and man["height"] == 1920 and man["fps"] == 60
    assert man["durationInFrames"] == 4000
    assert 61 <= man["durationSec"] <= 70
    assert not any(v["role"] == "melody" for v in man["music"]["voices"])
    assert all("♭" in c["display"] or "b" not in c["symbol"][1:2] for c in man["music"]["chords"])
