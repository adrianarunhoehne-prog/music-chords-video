"""Internal listening comparison for the owner: original excerpt + reconstruction at the same time,
with the current bar, the song time and the chord on screen. The owner hears whether the
reconstructed chords clash with the original.

The output CONTAINS THE ORIGINAL AUDIO. It is for the owner's private review only: it is written
under build/review/ (git-ignored, never exported or packaged) and labelled INTERN on screen.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

W, H, FPS = 1080, 1920, 30


def _ass_time(t: float) -> str:
    t = max(t, 0.0)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _mmss(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:04.1f}".replace(".", ",")


def subtitles(music: dict, *, song_start: float, label: str) -> str:
    bar = 240.0 / music["tempo"]["bpm"]
    off = music["tempo"].get("offsetSec", 0.0)
    dur = music["timebase"]["durationSec"]
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Chord,Inter,230,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1\n"
            "Style: Next,Inter,70,&H00A0A0A0,&H00A0A0A0,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1\n"
            "Style: Info,Inter,58,&H00DDDDDD,&H00DDDDDD,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,40,40,0,1\n"
            "Style: Warn,Inter,46,&H007AD2FF,&H007AD2FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,2,40,40,0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n") % (W, H)
    ev = [f"Dialogue: 0,{_ass_time(0)},{_ass_time(dur)},Warn,,0,0,120,,INTERN – enthält Originalton – nicht veröffentlichen",
          f"Dialogue: 0,{_ass_time(0)},{_ass_time(dur)},Info,,0,0,200,,Original + Nachbau ({label})"]
    from .arrangement import bar_sources
    if off > 1e-3:
        ev.append(f"Dialogue: 0,{_ass_time(0)},{_ass_time(off)},Info,,0,0,330,,Takt 0")
    for b in bar_sources(music):
        t, e = b["start"], min(b["start"] + bar, dur)
        ev.append(f"Dialogue: 0,{_ass_time(t)},{_ass_time(e)},Info,,0,0,330,,"
                  f"Takt {b['bar']}  ·  Original {_mmss(song_start + b['sourceStart'])}")
    chords = sorted(music["chords"], key=lambda c: c["start"])
    cursor = 0.0
    for i, c in enumerate(chords):
        if c["start"] > cursor + 0.05:      # gap: no chord
            ev.append(f"Dialogue: 0,{_ass_time(cursor)},{_ass_time(c['start'])},Chord,,0,0,0,,–")
        name = c.get("display", c["symbol"])
        nxt = chords[i + 1].get("display", chords[i + 1]["symbol"]) if i + 1 < len(chords) else chords[0].get("display", chords[0]["symbol"])
        ev.append(f"Dialogue: 0,{_ass_time(c['start'])},{_ass_time(c['end'])},Chord,,0,0,0,,{name}")
        ev.append(f"Dialogue: 0,{_ass_time(c['start'])},{_ass_time(c['end'])},Next,,0,0,0,,{{\\pos({W // 2},{H // 2 + 230})}}danach: {nxt}")
        cursor = c["end"]
    if cursor < dur - 0.05:
        ev.append(f"Dialogue: 0,{_ass_time(cursor)},{_ass_time(dur)},Chord,,0,0,0,,–")
    return head + "\n".join(ev) + "\n"


def arranged_original(original_wav: Path, music: dict, out_wav: Path) -> Path:
    """The original excerpt cut and joined in the bar order of music.json (lbe arrange --bars), so it
    lines up with the reconstruction. A section cut short by the end of the excerpt is padded with
    silence. Without a bar plan the excerpt is used as it is."""
    secs = [s for s in music.get("sections") or [] if "sourceStart" in s]
    if not secs:
        return original_wav
    parts, labels = [], []
    for i, s in enumerate(secs):
        length = s["end"] - s["start"]
        parts.append(f"[0:a]atrim=start={s['sourceStart']:.6f}:end={s['sourceEnd']:.6f},asetpts=PTS-STARTPTS,"
                     f"aresample=48000,apad=whole_dur={length:.6f}[p{i}]")
        labels.append(f"[p{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(secs)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(original_wav), "-filter_complex", graph,
                    "-map", "[a]", "-c:a", "pcm_s16le", str(out_wav)], check=True)
    return out_wav


def comparison_videos(original_wav: Path, recon_wav: Path, music: dict, out_dir: Path, *, song_start: float,
                      label: str, stem: str) -> list[Path]:
    """Two MP4s: both mixed together, and original left / reconstruction right (headphones)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ass = out_dir / f"{stem}.ass"
    ass.write_text(subtitles(music, song_start=song_start, label=label))
    original_wav = arranged_original(original_wav, music, out_dir / f"{stem}_original_arranged.wav")
    dur = music["timebase"]["durationSec"]
    norm = "aresample=48000,loudnorm=I=-18:TP=-3:LRA=11"
    mixes = {
        "zusammen": f"[0:a]{norm}[o];[1:a]{norm}[r];[o][r]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]",
        "links-original_rechts-nachbau": (f"[0:a]{norm},pan=mono|c0=0.5*c0+0.5*c1[o];[1:a]{norm},pan=mono|c0=0.5*c0+0.5*c1[r];"
                                          "[o][r]join=inputs=2:channel_layout=stereo,alimiter=limit=0.89[a]"),
    }
    outs = []
    for name, graph in mixes.items():
        out = out_dir / f"{stem}_INTERN_{name}.mp4"
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", str(original_wav), "-i", str(recon_wav),
               "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={dur:.3f}",
               "-filter_complex", graph + f";[2:v]subtitles='{ass.as_posix()}'[v]",
               "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "26", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
        outs.append(out)
    return outs
