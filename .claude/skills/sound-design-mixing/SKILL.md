---
name: sound-design-mixing
description: Render the audio reconstruction (warm pad, strings, sub bass, glass keys), manage instrument presets and the signature sound, and check loudness, true peak, balance, phone-speaker audibility, clicks and loop seam. Use in phase 7, when changing the sound, or when audio QA warns.
---
# Sound design + mixing (sound-design, audio-mixing)

- `lbe audio <id> [--preset signature_emotional|orchestral|digital_atmos|analog_pop]` →
  `build/audio/reconstruction.wav` (48 kHz/24-bit), stems, `audio-meta.json` with QA.
- Presets: `config/audio/instruments.json`. Synths in `engine/lbe/audio/synth.py`
  (deterministic numpy): warm_pad (PolyBLEP saws), glass_keys (FM), sub_bass (sine + saturation
  + band-passed "presence" layer for phone speakers). Strings: FluidSynth + FluidR3_GM (MIT).
  No paid plugins.
- `analog_pop` (2000s electronic pop): poly_synth (saw + PWM pulse, 24 dB filter envelope, drift,
  air), string_machine + `ensemble`, analog_bass (sub-oscillator an octave down), per-layer `fx`
  (highpass, lowpass, ensemble, chorus; LFO rates rounded to whole cycles per loop).
- `lbe soundcompare <id>`: measured comparison with the original section (HPSS, band levels,
  centroid, stereo width, stop tails) → SOUND_COMPARE.md. The original has vocals/drums: guide only;
  never chase its vocal-driven brightness, and never claim to model the record's synthesizer.
- Mastering (`effects.master`): HPF → glue compressor → loudness gain to −14 LUFS → 4×
  oversampled look-ahead limiter at −1 dBTP. Loops are processed circularly (3 s pre-roll) and
  the reverb/release tail is wrapped to the start.
- Audio QA (`audio/qa.py`): clipping, true peak, loudness, DC, mono compatibility, frequency
  balance, clicks (heuristic), immediate start, loop seam vs. all interior chord changes,
  phone-speaker check (bass deficit through a simulated small speaker). Confirm by listening.
- Guess the Song: `forbid_melody` – audio refuses melody voices.
- Changed only the mix? `lbe render <id> --preset … --remux` keeps the video stream.
- Electric guitar: preset `electric_guitar` = plucked-string model (`audio/guitar.py`, layer `pattern` =
  eighth-note strumming of the music.json chords) + layer fx `amp` / `cabinet`. Check tuning, decay and the
  roll-off against the original's guitar/harmony stems before choosing parameters.
- Original stems by owner decision only: episode.json `originalLayers` (block = looped song span, follow =
  the section's own bars; levels in LU against the bed) and `layerSections` (a preset layer only in some
  sections, e.g. our bass rests under the original bass). Verify alignment by onset cross-correlation
  (our layer vs original, aim ≤ 15 ms) – correct the grid with the separated drums, not by ear.
