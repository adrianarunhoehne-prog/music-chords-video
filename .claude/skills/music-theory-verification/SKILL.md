---
name: music-theory-verification
description: Verify detected chords against independent evidence, name keys, Roman numerals, borrowed chords and secondary dominants, spell notes correctly (B♭ vs A♯), and prepare the analysis-approval report. Use after `lbe analyze`, when the owner questions a chord, or when explaining harmony.
---
# Music theory + verification (music-theory, music-verification)

- `engine/lbe/verification/verify()` combines four sources per segment: own HMM recogniser,
  Essentia chords, bass analysis (chroma + pYIN) and Basic Pitch note coverage. Separate
  `rootLevel` and `qualityLevel`; overall = the lower. high → `detected_chord`/verified,
  medium → `detected_chord`/needs_review, low → `unverified_hypothesis`.
  Benchmark: 7 of 7 "high" segments were exactly right; medium/low need human review.
- Levels are agreement levels, not probabilities (`calibrated: false`). Say so in reports.
- Theory helpers (`engine/lbe/theory`): `parse_chord`, `identify(pcs, bass_pc)`,
  `parse_key`, `harmonic_context(key, chord)` → roman, function, borrowed (from the parallel
  key), secondary dominant, inversion name. Spelling follows the key (`Key.spell_pc`).
- On conflict (§10): re-run with alternatives (`--no-essentia` etc.), check bass and notes
  separately, list alternative names, render audible alternatives (`lbe audio` on a copy),
  mark uncertainty, pause the episode until the owner confirms.
- External reference (§10 cross-check): owner screenshots of a chord chart or app are recorded in
  `analysis/crosscheck.json` (entries per app bar, optional beat splits, bar alignment with its
  basis, key). `lbe crosscheck <id>` scores each external chord against the audio of its bar
  (`verification/crosscheck.py`: bass by CQT + pYIN, third and tones from a leakage-reduced
  treble chroma) → `analysis/CROSSCHECK.md`, `music.crosschecked.json`, re-arranged music.json.
  high = two independent sources agree; conflict = audio bass outside the external chord. An
  automatic chord app is a second machine opinion, not a human transcription – say so.
- The approval report (`analysis/ANALYSIS_REPORT.md`) must contain chord table with times,
  bass notes, notes, key + BPM, special harmonies, open uncertainties; add the reconstruction
  WAV and stills when sending it.
