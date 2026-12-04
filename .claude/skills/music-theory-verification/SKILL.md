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
  Minor keys count from natural minor (VI, VII, III; harmonic-minor V7/vii°7 are the key's own);
  major keys from major (♭VII, ♭VI borrowed). Display code uses `chord_context(symbol, key)`,
  not the `function` snapshot in music.json; `roman_display` turns b/# into ♭/♯.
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
- Hooktheory clipboard export (`hooktheory-clipboard-v1`): `verification/hooktheory.decode()`
  turns degrees/types/inversions/applied chords into symbols (unsupported features are listed,
  never guessed); store the decoded file in `analysis/`, the raw paste in `work/`, and add it to
  `references` in crosscheck.json with `firstBeatAtExcerptBar` and the alignment basis. Chords
  that differ in root or third from another reference stay `needs_review` even when the audio
  agrees – the owner decides. `lbe chordchart <id>` gives the owner a phone-readable chart.
- Tutorial screenshots (falling-note piano videos): read the sounding chord at the keyboard line and the
  next one above it, write `analysis/<id>.json` in the decoded format (`manual-chords-v1`, notes and
  screenshot per chord, durations with their basis), and add it to `references`; `repeats` only when the
  owner says the cycle is the section's pattern – state that assumption in `alignmentBasis`.
- The approval report (`analysis/ANALYSIS_REPORT.md`) must contain chord table with times,
  bass notes, notes, key + BPM, special harmonies, open uncertainties; add the reconstruction
  WAV and stills when sending it.
