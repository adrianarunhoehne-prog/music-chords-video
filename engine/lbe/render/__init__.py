"""Render orchestration: manifest -> Remotion (silent video) -> ffmpeg mux with the approved WAV.

Rules enforced here:
* Real episodes need an approved analysis whose music.json hash matches (PROJECT_SPEC §25).
* Final renders of real episodes need an approved preview.
* Internal tests (episode.internalTest = true) may skip approvals.
"""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from ..data import read_json, sha256_file, write_json
from ..paths import CONFIG_DIR, LOGS_DIR, ROOT
from .manifest import build_manifest


class ApprovalError(RuntimeError):
    pass


def check_approvals(episode: dict, music_path: Path, preset: str) -> None:
    if episode.get("internalTest"):
        return
    st = episode.get("status", {})
    appr = st.get("analysisApproval", {})
    if not appr.get("approved"):
        raise ApprovalError("analysis not approved: run the approval step first (PROJECT_SPEC §25 phase 5)")
    if appr.get("musicSha256") != sha256_file(music_path):
        raise ApprovalError("music.json changed after analysis approval: re-approve before rendering")
    if preset.startswith("final") and not st.get("previewApproval", {}).get("approved"):
        raise ApprovalError("final render requires an approved full preview (PROJECT_SPEC §25 phase 9)")


def _run(cmd: list[str], log: Path) -> float:
    t0 = time.time()
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a") as fh:
        fh.write(f"\n$ {' '.join(cmd)}\n")
        fh.flush()
        p = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT)
    if p.returncode != 0:
        raise RuntimeError(f"command failed ({p.returncode}); see {log}")
    return time.time() - t0


def render_episode(ep_dir: str | Path, *, preset: str = "preview", frames: str | None = None,
                   png: bool = False, out_name: str | None = None) -> dict:
    ep = Path(ep_dir).resolve()
    episode = read_json(ep / "episode.json")
    music_path = ep / "music.json"
    check_approvals(episode, music_path, preset)
    music = read_json(music_path)
    storyboard = read_json(ep / "storyboard.json")
    rp = json.loads((CONFIG_DIR / "rendering" / "presets.json").read_text())["presets"][preset]
    manifest = build_manifest(music, storyboard, episode, preset=preset)
    build = ep / "build"
    mpath = build / f"manifest.{preset}.json"
    write_json(mpath, manifest)
    wav = build / "audio" / "reconstruction.wav"
    if not wav.exists():
        raise FileNotFoundError(f"{wav} missing: run the audio step first")
    out_dir = ep / "exports"
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = out_name or f"{episode['id']}_{preset}"
    silent = build / f"{stem}.silent.mp4"
    final = out_dir / f"{stem}.mp4"
    log = LOGS_DIR / f"render_{episode['id']}_{preset}.log"
    cmd = ["node", "visual/render.mjs", "video", str(mpath), str(silent), "--crf", str(rp["crf"]), "--x264", rp["x264Preset"]]
    if frames:
        cmd += ["--frames", frames]
    if png:
        cmd += ["--png"]
    t_video = _run(cmd, log)
    loop = bool(read_json(music_path)["timebase"].get("loop"))
    mux = _mux_cmd(silent, wav, final, rp, loop=loop, whole=not frames)
    t_mux = _run(mux, log)
    info = {"episode": episode["id"], "preset": preset, "output": str(final.relative_to(ROOT)),
            "manifest": str(mpath.relative_to(ROOT)), "musicSha256": sha256_file(music_path),
            "audioSha256": sha256_file(wav), "videoSeconds": round(t_video, 1), "muxSeconds": round(t_mux, 1),
            "frames": manifest["durationInFrames"] if not frames else frames, "fps": manifest["fps"],
            "size": [manifest["width"], manifest["height"]], "log": str(log.relative_to(ROOT))}
    write_json(build / f"render-info.{preset}.json", info)
    silent.unlink(missing_ok=True)
    return info


def _video_seconds(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                          "-show_entries", "stream=nb_read_packets,r_frame_rate", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    st = json.loads(out)["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    return int(st["nb_read_packets"]) * den / num


def _mux_cmd(video: Path, wav: Path, out: Path, rp: dict, *, loop: bool, whole: bool) -> list[str]:
    """ffmpeg mux: video stream copied untouched; audio = approved WAV -> AAC from t=0.

    The output is cut to exactly the video's length (all frames kept). `-shortest` is not used:
    when the audio is a few ms shorter than the last frame (frames are whole 1/fps steps, the
    loop is sample-accurate), it cut 3 frames off the end. For a loop the audio input repeats, so
    that last fraction of a frame continues seamlessly with the loop's start; otherwise it is
    padded with silence. Partial renders (--frames) keep -shortest."""
    head = ["ffmpeg", "-v", "error", "-y", "-i", str(video)]
    tail = ["-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", rp["audioBitrate"], "-ar", "48000",
            "-movflags", "+faststart"]
    if not whole:
        return head + ["-i", str(wav)] + tail + ["-shortest", str(out)]
    secs = _video_seconds(video)
    audio_in = (["-stream_loop", "1", "-i", str(wav)] if loop else ["-i", str(wav)])
    return head + audio_in + tail + ([] if loop else ["-af", "apad"]) + ["-t", f"{secs:.6f}", str(out)]


def remux_episode(ep_dir: str | Path, *, preset: str = "preview") -> dict:
    """Incremental step (PROJECT_SPEC §31): only the audio changed (e.g. a new mix of the same
    music.json). The existing video stream is copied bit-for-bit and muxed with the new WAV.
    Refused if music.json changed since the video was rendered, because the picture would no
    longer match the music."""
    ep = Path(ep_dir).resolve()
    episode = read_json(ep / "episode.json")
    music_path = ep / "music.json"
    check_approvals(episode, music_path, preset)
    info_path = ep / "build" / f"render-info.{preset}.json"
    if not info_path.exists():
        raise FileNotFoundError(f"{info_path} missing: render the video first")
    info = read_json(info_path)
    if info["musicSha256"] != sha256_file(music_path):
        raise RuntimeError("music.json changed since this video was rendered: full re-render required")
    rp = json.loads((CONFIG_DIR / "rendering" / "presets.json").read_text())["presets"][preset]
    src = ROOT / info["output"]
    wav = ep / "build" / "audio" / "reconstruction.wav"
    tmp = src.with_suffix(".remux.mp4")
    log = LOGS_DIR / f"render_{episode['id']}_{preset}.log"
    loop = bool(read_json(music_path)["timebase"].get("loop"))
    mux = _mux_cmd(src, wav, tmp, rp, loop=loop, whole=isinstance(info.get("frames"), int))
    t_mux = _run(mux, log)
    tmp.replace(src)
    info.update({"audioSha256": sha256_file(wav), "muxSeconds": round(t_mux, 1), "remuxed": True})
    write_json(info_path, info)
    return info
