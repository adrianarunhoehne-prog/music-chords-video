---
name: music-analysis
description: Import a song file and analyse tempo, beats, key, chords, bass line and individual notes with the cached lbe pipeline; run the chord-recognition benchmark. Use in phases 2–4 of an episode, when re-analysing a section, or when judging detection accuracy.
---
# Music analysis (audio-ingestion, stem-separation, beat/tempo, chord detection, pitch transcription, bass)

- Import: `lbe import <id> <file> --start S --end E` – read-only copy in `source/` with sha256,
  ffprobe metadata, 44.1 kHz analysis excerpt `work/analysis.wav`. Refuses to overwrite.
- Analyse: `lbe analyze <id>` – results cached by audio hash + step version
  (`engine/lbe/analysis/pipeline.py`, `STEP_VERSIONS`); re-running unchanged audio is free.
  - Tempo/beats: librosa beat tracking on the percussive part (can be off ×2/×0.5; fails
    without drums – check against the song).
  - Key: Krumhansl-Schmuckler on chroma + Essentia KeyExtractor (AGPL, second opinion).
  - Chords: `analysis/chords.py` – linear CQT chroma (treble/bass), half-beat grid, template
    cosine with complexity prior, bass support, HMM Viterbi; Essentia ChordsDetection as a
    second opinion.
  - Bass: pYIN on a 250 Hz low-pass + chroma → inversions.
  - Notes: Basic Pitch (ONNX). Weak on reverb-heavy pads (note F1 ≈ 0.2 in the benchmark).
  - Stems: Demucs is not available in the cloud container (weights blocked); HPSS
    (harmonic/percussive) is used. With allowed hosts Demucs could be added as a step.
- Benchmark: `lbe benchmark` → `docs/benchmarks/chord_benchmark.json` (synthetic audio with
  known chords; an upper bound for real mixes). Report the numbers, never claim more.
- Never fill gaps by guessing: short or no-chord segments stay gaps in the report.
