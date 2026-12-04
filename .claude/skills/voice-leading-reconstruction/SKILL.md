---
name: voice-leading-reconstruction
description: Build voicings, voice assignment, common tones and MIDI from approved chord data (music.json); tune voice-leading weights; explain voice movements. Use in phase 7 (build), when a voicing sounds wrong, or when exporting MIDI.
---
# Voice leading + MIDI reconstruction (voice-leading, midi-reconstruction)

- `engine/lbe/voiceleading`: candidate voicings per chord (essential tones, doubling and mud
  penalties, minor-ninth penalty) → Viterbi over transitions (movement, leaps, held common
  tones, top-voice smoothness, parallel fifths/octaves). Loops are solved cyclically.
  Voice IDs via Hungarian matching (`bass`, `v1`…). Weights in `VLConfig`.
- Transcribed notes (`fixed_upper`, `fixed_bass`) are kept and preferred; everything the
  optimiser adds is `reconstructed_voicing`.
- `engine/lbe/arrangement`: segments → full music.json (chord spelling from chord tones,
  common tones tied, bass re-struck per chord, "build" articulation = `didactic_reconstruction`,
  ties across a loop seam). Authored test data: `build_from_progression(progression.json)`.
- Validate: `lbe build <id>` (schema + semantic checks: names vs MIDI, bass = lowest note,
  required tones, one note per voice). MIDI: `build/reconstruction.mid` (one track per voice,
  chord names as lyrics).
- Tests: `tests/test_voiceleading.py` (bass, essential tones, small moves, ties, restrikes).
