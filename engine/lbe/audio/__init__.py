"""Sound engine: MusicData -> stems -> mix -> mastered WAV (+ QA report).

The audio is rendered from music.json note events only; the video reads the same file.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import soundfile as sf

from ..paths import CONFIG_DIR
from . import effects, fluid, qa, synth


def load_presets() -> dict:
    return json.loads((CONFIG_DIR / "audio" / "instruments.json").read_text())["presets"]


def _select(notes: list[dict], which: str, music: dict) -> list[dict]:
    roles = {v["id"]: v["role"] for v in music["voices"]}
    audible = {v["id"]: v.get("audible", True) for v in music["voices"]}
    notes = [n for n in notes if audible.get(n["voiceId"], True)]
    if which == "upper":
        return [n for n in notes if roles.get(n["voiceId"]) == "harmony"]
    if which == "bass":
        return [n for n in notes if roles.get(n["voiceId"]) == "bass"]
    if which == "build":
        return [n for n in notes if n.get("articulation") == "build" and roles.get(n["voiceId"]) == "harmony"]
    if which == "melody":
        return [n for n in notes if roles.get(n["voiceId"]) == "melody"]
    raise ValueError(which)


def _interior_changes(music: dict) -> list[float]:
    """Times of all interior chord changes, the reference population for the loop-seam check."""
    if not music["timebase"].get("loop"):
        return []
    return [c["start"] for c in music["chords"][1:]]


def render_audio(music: dict, out_dir: str | Path, *, preset: str = "signature_emotional",
                 sr: int | None = None, write_stems: bool = True, forbid_melody: bool = False,
                 vocal_overlay: dict | None = None, ep_dir: str | Path | None = None) -> dict:
    """vocal_overlay: the episode's `vocalOverlay` (original vocals by owner decision, see
    audio/overlay.py); mixed after the reverb, before mastering, and reported in the meta."""
    t0 = time.time()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cfg = load_presets()[preset]
    sr = sr or music["timebase"]["sampleRate"]
    dur = music["timebase"]["durationSec"]
    loop = bool(music["timebase"].get("loop"))
    n_main = int(round(dur * sr))
    notes = [dict(n) for n in music["noteEvents"]]
    extension = 0.0
    if loop:
        # notes tied across the loop seam: the last note sounds on past the end (wrap_tail folds
        # it onto the start) and the tied first note is not attacked again
        tied = [n for n in notes if n.get("tiedFromPrevious") and abs(n["start"]) < 1e-6]
        for f in tied:
            partner = next((n for n in notes if n["voiceId"] == f["voiceId"] and n["midi"] == f["midi"]
                            and abs(n["end"] - dur) < 1e-6), None)
            if partner is not None:
                partner["end"] = dur + f["end"]
                extension = max(extension, f["end"])
                notes.remove(f)
    tail = int((6.0 + extension) * sr)
    total = n_main + tail
    if forbid_melody and _select(notes, "melody", music):
        raise ValueError("quiz audio must not contain an audible melody voice")
    stems: dict[str, np.ndarray] = {}
    for layer in cfg["layers"]:
        sel = _select(notes, layer["voices"], music)
        if not sel:
            continue
        if layer["type"] == "synth":
            buf = synth.render_notes(sel, layer["synth"], layer.get("params", {}), sr, total, pan=cfg.get("pan"))
        else:
            buf = fluid.render_program(sel, layer["program"], sr, total, gain=layer.get("fluidGain", 0.5))
        buf = effects.layer_fx(buf, sr, layer.get("fx"), loop_len=dur if loop else None)
        stems[layer["id"]] = buf * layer["gain"]
    mix = sum(stems.values())
    rv = cfg.get("reverb", {})
    mix = effects.reverb(mix, sr, rv.get("wet", 0.3), decay=rv.get("decay", 2.8),
                         predelay=rv.get("predelay", 0.022), damping_hz=rv.get("damping_hz", 6500))
    mix = effects.wrap_tail(mix, n_main) if loop else mix[:n_main]
    overlay_info = None
    if vocal_overlay:
        from .overlay import build_overlay, level_overlay
        vox, overlay_info = build_overlay(music, Path(ep_dir), vocal_overlay, sr)
        vox, gdb = level_overlay(mix, vox, sr, float(vocal_overlay.get("vocalVsBedLu", -1.0)))
        overlay_info["gainDb"] = gdb
        overlay_info["vocalVsBedLu"] = float(vocal_overlay.get("vocalVsBedLu", -1.0))
        mix = mix + vox
        stems["vocals_original"] = np.concatenate([vox, np.zeros((total - n_main, vox.shape[1]))])
    m = cfg.get("master", {})
    mastered, minfo = effects.master(mix, sr, m.get("targetLufs", -14.0), m.get("ceilingDb", -1.0), loop=loop)
    wav = out / "reconstruction.wav"
    sf.write(str(wav), mastered.astype(np.float32), sr, subtype="PCM_24")
    stem_files = {}
    if write_stems:
        sd = out / "stems"
        sd.mkdir(exist_ok=True)
        for k, v in stems.items():
            v = effects.wrap_tail(v, n_main) if loop else v[:n_main]
            p = sd / f"{k}.wav"
            peak = np.max(np.abs(v)) + 1e-9
            sf.write(str(p), (v / max(1.0, peak / 0.89)).astype(np.float32), sr, subtype="PCM_24")
            stem_files[k] = str(p.relative_to(out))
    report = qa.analyze(mastered, sr, target_lufs=m.get("targetLufs", -14.0), loop=loop,
                        seam_reference_secs=_interior_changes(music))
    report["phoneSpeaker"] = qa.phone_speaker_check({k: v[:n_main] for k, v in stems.items() if k != "vocals_original"}, sr)
    if report["phoneSpeaker"]["status"] in ("WARNING", "FAIL") and report["overall"] == "PASS":
        report["overall"] = report["phoneSpeaker"]["status"]
    if report["phoneSpeaker"]["status"] == "FAIL":
        report["overall"] = "FAIL"
    meta = {
        "musicId": music["id"], "musicRevision": music["revision"], "preset": preset,
        "sampleRate": sr, "samples": n_main, "durationSec": n_main / sr, "loop": loop,
        "file": wav.name, "stems": stem_files, "master": minfo, "qa": report, "vocalOverlay": overlay_info,
        "renderSeconds": round(time.time() - t0, 2),
    }
    (out / "audio-meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return meta
