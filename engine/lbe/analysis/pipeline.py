"""Analysis pipeline with file-based caching.

Each step writes JSON into <episode>/analysis/ and records the analysis-copy SHA-256 and
the step version. Re-running skips steps whose inputs did not change.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import librosa

from . import bass as bass_mod
from . import chords as chord_mod
from . import key as key_mod
from . import tempo as tempo_mod
from . import transcribe as tr_mod

STEP_VERSIONS = {"features": 1, "tempo": 3, "key": 2, "chords_lbe": 7, "chords_essentia": 1,
                 "bass": 5, "notes_basicpitch": 1}


class Cache:
    def __init__(self, folder: Path, audio_sha: str):
        self.folder = folder
        self.sha = audio_sha
        folder.mkdir(parents=True, exist_ok=True)

    def path(self, step: str) -> Path:
        return self.folder / f"{step}.json"

    def get(self, step: str):
        p = self.path(step)
        if p.exists():
            d = json.loads(p.read_text())
            if d.get("_audioSha256") == self.sha and d.get("_stepVersion") == STEP_VERSIONS[step]:
                return d["result"]
        return None

    def put(self, step: str, result, seconds: float):
        self.path(step).write_text(json.dumps({"_audioSha256": self.sha, "_stepVersion": STEP_VERSIONS[step],
                                               "_seconds": round(seconds, 2), "result": result}, indent=1) + "\n")
        return result


def _timed(cache: Cache, step: str, fn, log: list):
    hit = cache.get(step)
    if hit is not None:
        log.append({"step": step, "cached": True})
        return hit
    t = time.time()
    res = fn()
    log.append({"step": step, "cached": False, "seconds": round(time.time() - t, 2)})
    return cache.put(step, res, time.time() - t)


def run(audio_path: str | Path, out_dir: str | Path, audio_sha: str, *, use_essentia: bool = True,
        use_basic_pitch: bool = True, fixed_hop_sec: float | None = None) -> dict:
    out = Path(out_dir)
    cache = Cache(out, audio_sha)
    log: list = []
    y, sr = librosa.load(str(audio_path), sr=44100, mono=True)
    feat_holder: dict = {}

    def get_feat():
        if not feat_holder:
            feat_holder.update(chord_mod.features(y, sr))
        return feat_holder

    def tempo_step():
        f = get_feat()
        bt = librosa.frames_to_time(f["beats"], sr=sr, hop_length=f["hop"])
        if len(bt) < 8:
            return {"bpm": round(f["tempo"], 2), "beatTimes": [round(float(t), 4) for t in bt],
                    "refined": False, "downbeatSec": None, "level": "low",
                    "method": "librosa.beat.beat_track on percussive component",
                    "note": "too few beats to refine; bpm can be off by x2 or x0.5; check against the song"}
        chroma = np.log1p(100 * (f["chromaTreble"] + f["chromaBass"]) / max(float((f["chromaTreble"] + f["chromaBass"]).max()), 1e-9))
        return tempo_mod.refine_grid(f["yPercussive"], sr, f["tempo"], bt, chroma, f["frameTimes"], len(y) / sr)

    tempo = _timed(cache, "tempo", tempo_step, log)

    def key_step():
        f = get_feat()
        ks = key_mod.ks_key(f["chromaTreble"].sum(axis=1) + f["chromaBass"].sum(axis=1))
        return {"krumhanslSchmuckler": ks[:4], "essentia": key_mod.essentia_key(y, sr) if use_essentia else None}

    key = _timed(cache, "key", key_step, log)

    def chords_step():
        return chord_mod.recognize(get_feat(), fixed_hop_sec=fixed_hop_sec)

    segs = _timed(cache, "chords_lbe", chords_step, log)
    ess = _timed(cache, "chords_essentia", lambda: key_mod.essentia_chords(y, sr) if use_essentia else None, log)

    def bass_step():
        times, midi = bass_mod.bass_f0(y, sr)
        res = []
        for s in segs:
            if s["rootPc"] is None:
                res.append(None)
                continue
            res.append(bass_mod.segment_bass(s, times, midi))
        return res

    bass = _timed(cache, "bass", bass_step, log)
    notes = None
    if use_basic_pitch and tr_mod.available():
        notes = _timed(cache, "notes_basicpitch", lambda: tr_mod.transcribe(audio_path), log)
    summary = {"tempo": tempo, "key": key, "chords": segs, "essentiaChords": ess, "bass": bass,
               "notes": notes, "log": log}
    return summary


def stats(summary: dict) -> dict:
    segs = summary["chords"]
    return {"segments": len(segs), "noChord": sum(1 for s in segs if s["rootPc"] is None),
            "meanMargin": round(float(np.mean([s["margin"] for s in segs if s["margin"] is not None] or [0])), 4)}
