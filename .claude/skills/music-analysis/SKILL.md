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
    without drums – check against the song). Its tempo comes in coarse steps (129.2 / 143.6
    around 133), so `analysis/tempo.py` refines it to 0.01 BPM, fits the beat phase and puts
    bar 1 where chord changes concentrate; `tempo.json` shows `refined`, `downbeatSec` and the
    evidence. If a constant grid does not fit, the coarse result is kept and flagged. With a
    refined grid, chord boundaries snap to eighth notes (`cli.snap_to_grid`).
  - Real mixes with vocals: the treble chroma mostly shows the melody, and 808 bass glides give
    in-between pitches. Expect mostly `unverified_hypothesis` and plan an independent cross-check
    (example: Housewife, `episodes/housewife/analysis/REVIEW.md`).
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
- Episode length: `lbe analyze` repeats the analysed excerpt a whole number of times into a
  61–70 s seamless loop (closest to 66 s) and keeps the excerpt in `analysis/music.excerpt.json`;
  `lbe arrange <id> --repeats N` redoes it. If no whole number fits, the report lists excerpt
  lengths that do – ask the owner for section boundaries that fit (whole bars), never pad or
  invent material.
- Expect wrong answers at "medium": in the smoke test an inversion (C/E) came out as Em at
  medium confidence, and two chords merged into one segment. Without drums the tempo was wrong
  (99 instead of 72 BPM). Every segment still needs the owner's review.
