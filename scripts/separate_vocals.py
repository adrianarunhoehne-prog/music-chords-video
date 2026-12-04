"""Separate the vocal stem of a local audio file with Demucs (htdemucs_ft vocals model).

Runs in its own venv (.venv-demucs: CPU PyTorch + demucs 4.1.0, MIT) so the engine's venv stays
small. The model file is the official Demucs release (dl.fbaipublicfiles.com/demucs/
hybrid_transformer/04573f0d-f3cf25b2.th, the vocals model of the htdemucs_ft bag); it is passed
as a local folder, nothing is downloaded here.

Input and output are copyrighted audio: keep them in the episode's git-ignored work/ folder.

    .venv-demucs/bin/python scripts/separate_vocals.py IN.wav OUT.wav --models DIR [--shifts 2]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from demucs.apply import apply_model
from demucs.pretrained import get_model

SIG = "04573f0d"  # htdemucs_ft: the model fine-tuned for vocals


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--models", type=Path, required=True, help="folder with 04573f0d-f3cf25b2.th")
    ap.add_argument("--shifts", type=int, default=2, help="random time shifts averaged (quality vs. time)")
    a = ap.parse_args()

    torch.manual_seed(0)  # shifts are random: fixed seed = reproducible stem
    model = get_model(SIG, repo=a.models)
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
    vocals = src[model.sources.index("vocals")].numpy().T
    a.out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(a.out), vocals.astype(np.float32), sr, subtype="PCM_24")
    print(f"vocals -> {a.out} ({vocals.shape[0] / sr:.3f} s, peak {np.abs(vocals).max():.3f})")


if __name__ == "__main__":
    main()
