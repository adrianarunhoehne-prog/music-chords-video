# Claude review of the automatic analysis – Housewife (Tate McRae)

Date: 2026-12-04 · Status: **production paused (§10)**. Most chords are unconfirmed. Nothing here
is approved. The owner has not reviewed it yet.

## Excerpt and grid (measured)
- Tempo **133.0 BPM**, measured the same way in six song sections (onset autocorrelation).
  - An earlier status message said 136 BPM. That was wrong: librosa reports tempo in coarse
    steps, and 136.0 and 129.2 are the two steps on either side of the true tempo. Fixed in the
    engine (`lbe.analysis.tempo`).
- Bar grid: the chord changes fall on beat 1 in every section. The grid continues through the
  break without shifting.
- Excerpt: song 141.97–208.74 s = **37 bars = 66.77 s**, played once as a seamless loop.

| Bars | Song time | Section (by loudness and harmonic change) |
|---|---|---|
| 1–16 | 2:21.9–2:50.8 | bridge (quiet) |
| 17 | 2:50.8–2:52.6 | near silence |
| 18–19 | 2:52.6–2:56.2 | build-up into the chorus |
| 20–33 | 2:56.2–3:21.4 | final chorus (loud) |
| 34–37 | 3:21.4–3:28.7 | outro (quiet), end of song |

- The owner asked for "bridge and chorus from 2:21". The 4-bar outro is included so that the
  excerpt fits 61–70 s without repeats. Alternative without the outro: song bars 76–110,
  2:18.3–3:21.4 = 35 bars = 63.2 s, which includes 2 bars before the bridge.
  - This is the owner's choice at the approval stop.
- The loop seam goes from the quiet outro back into the quiet bridge.

## Chord evidence (honest status)
- Automatic result: 30 chord events. Only **2 have high agreement** (G♯m in bar 14, F♯ in bar 33).
  Every other event is `unverified_hypothesis`, and 7 of them conflict between methods.
- Why: the vocal dominates the mid and high range, so the treble chroma mostly shows the melody.
  The bass is a gliding 808, so pitch tracking gives in-between values (F, G, D) that a chord
  root cannot have.
- Key: Essentia says A♭ minor (= G♯ minor). The chord roots that are fairly stable (E, F♯,
  G♯m, B, C♯m, D♯m) are all diatonic to **G♯ minor / B major**. Krumhansl-Schmuckler's
  "C♯ minor" (score 0.19) is not plausible here.
- Bass line in the final chorus: two methods (CQT bass chroma and pYIN on a low-passed signal)
  roughly agree on F♯ | F♯→D♯/E | E | G♯ | F♯ | F♯→D♯/E | E | C♯/D | G♯ | F♯ | E | G♯ | F♯ | F♯.
  - This is consistent with a harmony moving around F♯ – E – G♯m. The chord qualities (m7, maj7,
    6, add9) are **not** confirmed.
- Bridge: the two bass methods disagree in several bars (for example bars 2–4: D♯/A♯ against
  E/B).

## Cross-check with the owner's chord app (2026-12-04)
- Source: owner screenshots of a chord app that plays the same YouTube lyric video ("Tate McRae – Housewife
  (Lyrics)", 7clouds). The app shows key B and 133 BPM. The owner says the bridge starts at app bar 80, at
  player time 2:22. Alignment: app bar = excerpt bar + 79 (matches the bass in nearly every bar).
- The app's chords are most likely automatic, so they are a second machine opinion and not a human
  transcription. App name not yet confirmed.
- `lbe crosscheck housewife` → `CROSSCHECK.md`: 39 chord spans – **22 high** (app and audio agree),
  1 medium, 10 low, **6 conflict**.
  - high: bridge bars 1 and 9–16; the final chorus, bars 20–33, except bar 27.
  - conflicts, with the audio's own reading:

    | Bar | Song time | App | Audio |
    |---|---|---|---|
    | 3 | 2:25.6 | G♯m | A♯ bass, no clear third |
    | 7–8 | 2:32.8–2:36.4 | F♯ | B bass, tones B D♯ F♯ A♯ → Bmaj7 (the automatic analysis also said Bmaj7) |
    | 18–19 | 2:52.6–2:56.2, build-up | G♯m | quiet, strong C♯, no clear chord |
    | 27 | 3:08.9 | E | C♯ bass, tones C♯ E G♯ B → C♯m7 (automatic: C♯m9) |

  - low (the app's chord is plausible but the audio evidence is weak): bars 2, 4–6 and 16 (beat 3), where the
    bass glides or reads as a chord tone other than the root; outro bars 35–37 (fade with vocal).
- Still missing: app bar 96 = excerpt bar 17 (near silence at 2:51). The automatic result is kept there for now
  (Bmaj7 plus a 0.45 s Cmaj9 conflict), which is probably noise.
- Key set to **B major** (medium): from the app's key, Essentia's A♭ minor (relative) and the diatonic chords.
- Extensions are not added where the app shows triads: the frequent D♯ over E is most likely the vocal.

## Owner decision (2026-12-04)
- The owner wrote **"Die app ist richtig"** in answer to the conflict table.
  - The app's chord is used at all 17 spans where the audio was weaker (medium or low) or disagreed
    (conflict). These spans are now `detected_chord` / `approved`.
  - Their measured agreement level is unchanged: low or conflict stays in the confidence basis, so the
    record still shows what the audio said.
- Bar 17 (2:50.8, the stop) has no app data yet. Most of the bar is near silence (median level 25 dB below
  the excerpt), so it is a gap with no chord instead of the noise-level automatic detections.
- music.json now holds 39 chords: 22 verified (app and audio agree) and 17 approved by the owner's decision.
- Reconstruction audio built (`lbe audio`). Audio QA: WARNING overall.
  - clicks: 1 at 30.756 s. This is the re-entry after the silent bar. The waveform rises over about
    10 ms with no sample discontinuity, so it is an attack, not a digital click. Confirm by listening.
  - loopSeam: the seam level change is −2.7 dB; the interior range starts at −0.5 dB.
  - All other checks PASS.

## What is needed before approval
1. Optional: screenshot of app bar 96. If the app shows a chord there, bar 17 gets it.
2. The owner listens to the reconstruction and gives explicit approval of the analysis (phase 5).
