"""Separate a local audio file into stems with Demucs (all sources of one pretrained model).

    .venv-demucs/bin/python scripts/separate_stems.py IN.wav OUT_DIR --models DIR [--sig 5c90dfd2] [--shifts 1]

Models (official Demucs releases from dl.fbaipublicfiles.com/demucs/hybrid_transformer/, MIT):
  5c90dfd2-34c22ccb.th  htdemucs_6s: drums, bass, other, vocals, guitar, piano (guitar/piano are the
                        weaker sources by Demucs' own account)
  04573f0d-f3cf25b2.th  htdemucs_ft vocals model (best vocals; see separate_vocals.py)
The model file is passed as a local folder; nothing is downloaded here. Runs in .venv-demucs.

Input and stems are copyrighted audio: keep them in the episode's git-ignored work/ folder.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from demucs.apply import apply_model
from demucs.pretrained import get_model


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--models", type=Path, required=True)
    ap.add_argument("--sig", default="5c90dfd2")
    ap.add_argument("--shifts", type=int, default=1)
    a = ap.parse_args()

    torch.manual_seed(0)
    model = get_model(a.sig, repo=a.models)
    model.eval()
    y, sr = sf.read(str(a.inp), always_2d=True, dtype="float32")
    if sr != model.samplerate:
        raise SystemExit(f"input is {sr} Hz, the model needs {model.samplerate} Hz")
    wav = torch.from_numpy(y.T.copy())
    if wav.shape[0] == 1:
        wav = wav.repeat(2, 1)
    ref = wav.mean(0)
    mean, std = ref.mean(), ref.std()
    with torch.no_grad():
        src = apply_model(model, ((wav - mean) / std)[None], shifts=a.shifts, split=True, overlap=0.25,
                          progress=False)[0]
    src = src * std + mean
    a.out_dir.mkdir(parents=True, exist_ok=True)
    for name, s in zip(model.sources, src):
        x = s.numpy().T.astype(np.float32)
        sf.write(str(a.out_dir / f"{name}.wav"), x, sr, subtype="PCM_24")
        print(f"{name:7s} -> {a.out_dir / (name + '.wav')} (peak {np.abs(x).max():.3f})")


if __name__ == "__main__":
    main()
