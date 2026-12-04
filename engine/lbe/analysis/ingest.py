"""Audio / MIDI import into an episode folder.

Originals are never modified: they are copied byte-for-byte into
episodes/<id>/source/ (read-only, SHA-256 recorded), and all processing works on a
derived analysis copy in episodes/<id>/work/. Audio files are gitignored.
"""
from __future__ import annotations

import json
import shutil
import stat
import subprocess
from pathlib import Path

from ..data import sha256_file

AUDIO_EXT = {".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".opus", ".aiff", ".aif", ".wma"}
MIDI_EXT = {".mid", ".midi"}


def ffprobe(path: str | Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def import_source(src: str | Path, episode_dir: str | Path, *, start: float | None = None,
                  end: float | None = None, sr: int = 44100) -> dict:
    src = Path(src)
    ep = Path(episode_dir)
    if not src.exists():
        raise FileNotFoundError(src)
    ext = src.suffix.lower()
    if ext not in AUDIO_EXT | MIDI_EXT:
        raise ValueError(f"unsupported file type {ext}; supported: {sorted(AUDIO_EXT | MIDI_EXT)}")
    (ep / "source").mkdir(parents=True, exist_ok=True)
    (ep / "work").mkdir(parents=True, exist_ok=True)
    digest = sha256_file(src)
    dst = ep / "source" / src.name
    if dst.exists():
        if sha256_file(dst) != digest:
            raise FileExistsError(f"{dst} exists with different content; refusing to overwrite an original")
    else:
        shutil.copy2(src, dst)
        dst.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    info: dict = {"original": str(src), "stored": str(dst.relative_to(ep)), "sha256": digest,
                  "bytes": dst.stat().st_size, "type": "midi" if ext in MIDI_EXT else "audio"}
    if ext in MIDI_EXT:
        import pretty_midi
        pm = pretty_midi.PrettyMIDI(str(dst))
        info["midi"] = {"instruments": [{"name": i.name, "program": i.program, "isDrum": i.is_drum,
                                         "notes": len(i.notes)} for i in pm.instruments],
                        "durationSec": pm.get_end_time()}
    else:
        probe = ffprobe(dst)
        a = next((s for s in probe["streams"] if s.get("codec_type") == "audio"), None)
        if a is None:
            raise ValueError("no audio stream found")
        info["probe"] = {"codec": a.get("codec_name"), "sampleRate": int(a.get("sample_rate", 0)),
                         "channels": a.get("channels"), "durationSec": float(probe["format"].get("duration", 0)),
                         "bitRate": probe["format"].get("bit_rate")}
        work = ep / "work" / "analysis.wav"
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if start is not None:
            cmd += ["-ss", f"{start:.3f}"]
        if end is not None:
            cmd += ["-to", f"{end:.3f}"]
        cmd += ["-i", str(dst), "-ac", "2", "-ar", str(sr), "-c:a", "pcm_f32le", str(work)]
        subprocess.run(cmd, check=True)
        info["analysisCopy"] = {"file": str(work.relative_to(ep)), "sampleRate": sr,
                                "excerpt": {"start": start, "end": end}, "sha256": sha256_file(work)}
    (ep / "work" / "import.json").write_text(json.dumps(info, indent=2) + "\n")
    return info
