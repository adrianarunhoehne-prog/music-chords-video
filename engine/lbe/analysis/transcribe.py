"""Polyphonic note transcription with Spotify Basic Pitch (Apache-2.0), ONNX runtime.

Installed with --no-deps (TensorFlow has no Python 3.13 wheels); basic-pitch picks the
bundled nmp.onnx model automatically when onnxruntime is present.
"""
from __future__ import annotations

from pathlib import Path


def available() -> bool:
    try:
        import basic_pitch  # noqa: F401
        import onnxruntime  # noqa: F401
        return True
    except Exception:
        return False


def transcribe(audio_path: str | Path, *, onset_threshold: float = 0.5, frame_threshold: float = 0.3,
               min_note_ms: float = 120.0, min_hz: float = 30.0, max_hz: float = 2000.0) -> list[dict]:
    import logging
    logging.getLogger().setLevel(logging.ERROR)
    from basic_pitch import ICASSP_2022_MODEL_PATH
    from basic_pitch.inference import predict
    _, _, events = predict(str(audio_path), ICASSP_2022_MODEL_PATH, onset_threshold=onset_threshold,
                           frame_threshold=frame_threshold, minimum_note_length=min_note_ms,
                           minimum_frequency=min_hz, maximum_frequency=max_hz)
    notes = [{"start": float(s), "end": float(e), "midi": int(p), "amplitude": float(a)}
             for s, e, p, a, *_ in events]
    notes.sort(key=lambda n: (n["start"], n["midi"]))
    return notes


def notes_in_segment(notes: list[dict], start: float, end: float, min_overlap: float = 0.5) -> list[dict]:
    dur = end - start
    out = []
    for n in notes:
        ov = min(end, n["end"]) - max(start, n["start"])
        if ov > 0 and ov >= min_overlap * min(dur, n["end"] - n["start"]):
            out.append(n)
    return out
