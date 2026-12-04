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
    if which == "upper_bass8va":
        # the chord plus the bass note an octave up on the guitar's low strings (a doubling of a
        # visible note, as guitar shapes put the root low; no new pitch class)
        up = [n for n in notes if roles.get(n["voiceId"]) == "harmony"]
        low = [{**n, "midi": n["midi"] + 12, "voiceId": "bass8va", "doubling": "bass +8va"}
               for n in notes if roles.get(n["voiceId"]) == "bass"]
        low = [n for n in low if not any(u["midi"] == n["midi"] and u["start"] < n["end"] and u["end"] > n["start"] for u in up)]
        return low + up
    if which == "melody":
        return [n for n in notes if roles.get(n["voiceId"]) == "melody"]
    raise ValueError(which)


def _in_sections(sel: list[dict], music: dict, ids: list[str], tied_pairs: list, dur: float) -> list[dict]:
    """Notes of a layer that plays only in some sections (e.g. our bass rests where the original
    band plays): notes are cut to the active sections' time ranges. An entry is a section id
    or a [start, end] range in seconds."""
    by_id = {s["id"]: (s["start"], s["end"]) for s in music.get("sections") or []}
    spans = sorted(tuple(map(float, x)) if isinstance(x, (list, tuple)) else by_id[x]
                   for x in ids if isinstance(x, (list, tuple)) or x in by_id)
    if not spans:
        raise ValueError(f"layer sections {ids} not found in music.json")
    out = []
    for n in sel:
        for a, b in spans:
            st, en = max(n["start"], a), min(n["end"], b if b < dur - 1e-6 else max(b, n["end"]))
            if en - st > 1e-3:
                out.append({**n, "start": round(st, 6), "end": round(en, 6)})
    kept_ids = {id(n) for n in sel}
    for first, partner in tied_pairs:  # the partner at the end was dropped: the first note sounds itself
        if id(partner) in kept_ids and not any(o["voiceId"] == partner["voiceId"] and o["end"] > dur for o in out):
            if spans[0][0] <= 1e-6:
                out.append(dict(first, tiedFromPrevious=False))
    return out


def _render_synth_layer(sel: list[dict], layer: dict, music: dict, cfg: dict, sr: int, total: int, dur: float) -> np.ndarray:
    """One synth layer. Palm-muted strokes use the layer's muteParams; doubleTrack renders the
    (strummed) part twice with other humanising seeds, panned left and right (double-tracked
    rhythm guitars), so each side gets its own amp in the layer fx."""
    params = layer.get("params", {})

    def render(notes: list[dict], pan: dict | None, seed_off: int = 0) -> np.ndarray:
        p = {**params, "seed": int(params.get("seed", 0)) + seed_off}
        mp = {**p, **layer.get("muteParams", {})}
        buf = synth.render_notes([n for n in notes if not n.get("palmMute")], layer["synth"], p, sr, total, pan=pan)
        muted = [n for n in notes if n.get("palmMute")]
        if muted:
            buf = buf + synth.render_notes(muted, layer["synth"], mp, sr, total, pan=pan)
        return buf

    dt = layer.get("doubleTrack")
    if not dt:
        return render(sel, cfg.get("pan"))
    if not layer.get("pattern"):
        raise ValueError("doubleTrack needs a strum pattern (the two takes differ in their humanising)")
    from .guitar import strum
    t = music["tempo"]
    raw = layer["_raw_sel"]
    side = float(dt.get("pan", 0.9))
    voices = {n["voiceId"] for n in raw}
    takes = []
    for k, sgn in enumerate((-1.0, 1.0)):
        pat = {**layer["pattern"], "seed": int(layer["pattern"].get("seed", 0)) + k * int(dt.get("seedOffset", 101))}
        notes = strum(raw, bpm=t["bpm"], offset=t.get("offsetSec", 0.0), duration=dur, p=pat)
        takes.append(render(notes, {v: sgn * side for v in voices}, seed_off=k * 7919))
    return (takes[0] + takes[1]) / np.sqrt(2)


def _interior_changes(music: dict) -> list[float]:
    """Times of all interior chord changes, the reference population for the loop-seam check."""
    if not music["timebase"].get("loop"):
        return []
    return [c["start"] for c in music["chords"][1:]]


def render_audio(music: dict, out_dir: str | Path, *, preset: str = "signature_emotional",
                 sr: int | None = None, write_stems: bool = True, forbid_melody: bool = False,
                 vocal_overlay: dict | None = None, ep_dir: str | Path | None = None,
                 original_layers: dict | None = None, excerpt_song_start: float = 0.0,
                 layer_sections: dict | None = None) -> dict:
    """vocal_overlay: the episode's `vocalOverlay` (original vocals by owner decision, see
    audio/overlay.py); original_layers: the episode's `originalLayers` (several original stems by
    owner decision). Both are mixed after the reverb, before mastering, and reported in the meta.
    layer_sections: {preset layer id: [section ids]} – the episode lets a layer play only there."""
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
    tied_pairs = []  # (first note at 0, its partner at the end) – restored if a layer drops the partner
    if loop:
        tied_pairs = [(f, n) for f in music["noteEvents"] if f.get("tiedFromPrevious") and abs(f["start"]) < 1e-6
                      for n in notes if n["voiceId"] == f["voiceId"] and n["midi"] == f["midi"] and n["end"] > dur]
    tail = int((6.0 + extension) * sr)
    total = n_main + tail
    if forbid_melody and _select(notes, "melody", music):
        raise ValueError("quiz audio must not contain an audible melody voice")
    stems: dict[str, np.ndarray] = {}
    for layer in cfg["layers"]:
        if layer.get("pattern"):     # strummed: every stroke is a new attack, ties do not apply
            sel = _select([dict(n) for n in music["noteEvents"]], layer["voices"], music)
        else:
            sel = _select(notes, layer["voices"], music)
        only = (layer_sections or {}).get(layer["id"])
        if only:
            sel = _in_sections(sel, music, only, tied_pairs, dur)
        if layer.get("pattern"):
            from .guitar import strum
            t = music["tempo"]
            layer = {**layer, "_raw_sel": sel}
            sel = strum(sel, bpm=t["bpm"], offset=t.get("offsetSec", 0.0), duration=dur, p=layer["pattern"])
        if not sel:
            continue
        if layer["type"] == "synth":
            buf = _render_synth_layer(sel, layer, music, cfg, sr, total, dur)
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
    layers_info = None
    if original_layers:
        from .overlay import build_original_layers
        orig, layers_info = build_original_layers(music, Path(ep_dir), original_layers, sr, mix, excerpt_song_start)
        mix = mix + orig
        stems["original_layers"] = np.concatenate([orig, np.zeros((total - n_main, 2))])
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
    report["phoneSpeaker"] = qa.phone_speaker_check({k: v[:n_main] for k, v in stems.items() if k not in ("vocals_original", "original_layers")}, sr)
    if report["phoneSpeaker"]["status"] in ("WARNING", "FAIL") and report["overall"] == "PASS":
        report["overall"] = report["phoneSpeaker"]["status"]
    if report["phoneSpeaker"]["status"] == "FAIL":
        report["overall"] = "FAIL"
    meta = {
        "musicId": music["id"], "musicRevision": music["revision"], "preset": preset,
        "sampleRate": sr, "samples": n_main, "durationSec": n_main / sr, "loop": loop,
        "file": wav.name, "stems": stem_files, "master": minfo, "qa": report, "vocalOverlay": overlay_info,
        "originalLayers": ({"layers": layers_info, "decision": original_layers.get("decision", ""), "cleared": False}
                           if layers_info else None),
        "renderSeconds": round(time.time() - t0, 2),
    }
    (out / "audio-meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return meta
