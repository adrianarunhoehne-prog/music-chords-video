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

## What is needed before approval
An independent cross-check of the chords: screenshots of the chord names in the piano tutorial
the owner mentioned (bridge, final chorus, outro), plus the video's title and whether it is in
the original key.
- These are used as evidence to compare with the audio, never as the only source.
- If no cross-check is possible, the episode can only use the confirmed parts, or it stays paused.
