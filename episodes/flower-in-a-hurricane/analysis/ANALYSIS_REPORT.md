# Analysis report – Justice – Flower In A Hurricane (feat. Tame Impala, SZA, and King Gizzard & the Lizard Wizard)

Section: chorus (65.083–97.454 s)

**Status: waiting for analysis approval (PROJECT_SPEC §25 phase 5).** Nothing is rendered before approval.

Confidence levels are rule-based agreement levels between independent methods, not calibrated probabilities.

- Key: **Bb minor** – low (Krumhansl-Schmuckler Bb minor (0.2444); Essentia C# minor)
- Tempo: **126.05 BPM** – constant tempo assumed (the tracker's beats lie on the grid, 90th-percentile residual 34 ms); downbeat contrast 1.29 – a rule-based estimate, not a downbeat model; check bar 1 against the song

| # | Start | End | Chord | Classification | Root | Quality | Overall | Status | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.00 | 11.16 | Dbmaj9 | unverified_hypothesis | low | low | low | needs_review | template score 0.603, margin to next label 0.0142<br>Essentia: C#m (strength 0.692)<br>bass: Db (root; bass pitch class equals chord root)<br>transcribed pitch classes [1, 4, 6, 8, 11], chord-tone coverage 0.4, outside share 0.433<br>root evidence: low; chord-quality evidence: low (extension tones NOT confirmed in transcription) |
| 1 | 11.16 | 13.54 | Cm9 | unverified_hypothesis | low | low | low | conflict | template score 0.6168, margin to next label 0.0186<br>Essentia: B (strength 0.764)<br>bass: B (non_chord_bass; bass pitch class not in chord (share 0.134): passing tone, pedal or misdetection)<br>transcribed pitch classes [3, 4, 6, 9, 11], chord-tone coverage 0.2, outside share 0.655<br>root evidence: low; chord-quality evidence: low (extension tones NOT confirmed in transcription) |
| 2 | 13.54 | 19.25 | Dbmaj9 | unverified_hypothesis | low | low | low | needs_review | template score 0.6036, margin to next label 0.0141<br>Essentia: C#m (strength 0.699)<br>bass: Db (root; bass pitch class equals chord root)<br>transcribed pitch classes [1, 4, 6, 8, 11], chord-tone coverage 0.4, outside share 0.614<br>root evidence: low; chord-quality evidence: low (extension tones NOT confirmed in transcription) |
| 3 | 19.25 | 22.11 | Dbsus2 | unverified_hypothesis | high | low | low | needs_review | template score 0.6202, margin to next label 0.0062<br>Essentia: C#m (strength 0.699)<br>bass: Db (root; bass pitch class equals chord root)<br>transcribed pitch classes [1, 3, 4, 8], chord-tone coverage 1.0, outside share 0.216<br>root evidence: high; chord-quality evidence: low (extension tones confirmed in transcription) |
| 4 | 22.11 | 26.16 | Dbmaj9 | unverified_hypothesis | low | low | low | needs_review | template score 0.5991, margin to next label 0.0129<br>Essentia: F# (strength 0.613)<br>bass: Db (root; bass pitch class equals chord root)<br>transcribed pitch classes [1, 3, 4, 6, 8, 11], chord-tone coverage 0.6, outside share 0.456<br>root evidence: low; chord-quality evidence: low (extension tones NOT confirmed in transcription) |
| 5 | 26.16 | 27.82 | Bmaj9 | unverified_hypothesis | low | low | low | needs_review | template score 0.5958, margin to next label 0.0037<br>Essentia: B (strength 0.667)<br>bass: A (non_chord_bass; bass pitch class not in chord (share 0.156): passing tone, pedal or misdetection)<br>transcribed pitch classes [3, 4, 9, 11], chord-tone coverage 0.4, outside share 0.329<br>root evidence: low; chord-quality evidence: low (extension tones NOT confirmed in transcription) |
| 6 | 27.82 | 32.37 | Dbmaj9 | unverified_hypothesis | low | low | low | conflict | template score 0.602, margin to next label 0.0164<br>Essentia: F#m (strength 0.621)<br>bass: Gb (non_chord_bass; bass pitch class not in chord (share 0.15): passing tone, pedal or misdetection)<br>transcribed pitch classes [1, 4, 6, 8, 11], chord-tone coverage 0.4, outside share 0.634<br>root evidence: low; chord-quality evidence: low (extension tones NOT confirmed in transcription) |

## Alternatives for segments below high confidence

- 0.00–11.16 s **Dbmaj9**: Dbsus2 (0.5888), Dbm9 (0.5867), Dbm (0.5817)
- 11.16–13.54 s **Cm9**: Bmaj9 (0.5982), Cm7b5 (0.596), Cdim (0.5921)
- 13.54–19.25 s **Dbmaj9**: Dbm9 (0.5895), Dbm (0.5819), Dbdim (0.579)
- 19.25–22.11 s **Dbsus2**: Dbm9 (0.614), Absus4 (0.6056), Dbm (0.6037)
- 22.11–26.16 s **Dbmaj9**: Dbm9 (0.5862), Dbsus2 (0.5804), Dmaj9 (0.5772)
- 26.16–27.82 s **Bmaj9**: Cm9 (0.5921), Bmaj7 (0.5877), Cmaj9 (0.5813)
- 27.82–32.37 s **Dbmaj9**: Dbmaj7 (0.5856), Dmaj9 (0.5816), Db9 (0.5716)

## What the video will contain

- 7 chord events, 23 note events (voicings: transcribed notes where confirmed, otherwise reconstructed by voice-leading optimisation).
- Every reconstructed voicing is labelled `reconstructed_voicing`; it is a plausible arrangement, not a claim about the record.

## To approve

Reply with an explicit approval (or corrections). Claude then runs `lbe approve-analysis <id> --by <your name>`.

## Episode length

Bars 1–8, 1–8, 1–8, 1–9 of the analysed excerpt are played in this order as a 62.83 s seamless loop (the episode length; plan in episode.json `arrangement`). Chords, classifications and confidence are copied from those bars; voicings are re-optimised so the loop seam is voiced like every other chord change.
