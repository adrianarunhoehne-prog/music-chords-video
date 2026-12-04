"""FluidSynth + SoundFont rendering (FluidR3_GM, MIT licence) for strings and piano.

FluidSynth's own reverb and chorus are disabled: all effects come from lbe.audio.effects
so every stem shares one controlled space.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pretty_midi
import soundfile as sf
from scipy.signal import resample_poly

from ..paths import soundfont_path


def available() -> bool:
    return shutil.which("fluidsynth") is not None and soundfont_path() is not None


def render_program(notes: list[dict], program: int, sr: int, total_samples: int, *,
                   gain: float = 0.5, tail: float = 4.0, transpose: int = 0) -> np.ndarray:
    if not available():
        raise RuntimeError("fluidsynth or FluidR3_GM.sf2 not found (apt-get install fluidsynth fluid-soundfont-gm)")
    pm = pretty_midi.PrettyMIDI(initial_tempo=120)
    inst = pretty_midi.Instrument(program=program)
    end_t = 0.0
    for n in notes:
        inst.notes.append(pretty_midi.Note(velocity=int(n.get("velocity", 90)), pitch=int(n["midi"]) + transpose,
                                           start=float(n["start"]), end=float(n["end"])))
        end_t = max(end_t, float(n["end"]))
    # a silent controller event extends the render so release tails are not cut
    inst.control_changes.append(pretty_midi.ControlChange(number=110, value=0, time=end_t + tail))
    pm.instruments.append(inst)
    with tempfile.TemporaryDirectory() as td:
        mid = Path(td) / "in.mid"
        wav = Path(td) / "out.wav"
        pm.write(str(mid))
        cmd = ["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", str(gain), "-r", str(sr),
               "-F", str(wav), "-O", "float", str(soundfont_path()), str(mid)]
        subprocess.run(cmd, check=True, capture_output=True)
        audio, file_sr = sf.read(str(wav), always_2d=True)
    if file_sr != sr:
        audio = resample_poly(audio, sr, file_sr, axis=0)
    out = np.zeros((total_samples, 2))
    k = min(total_samples, len(audio))
    out[:k] = audio[:k, :2]
    return out
