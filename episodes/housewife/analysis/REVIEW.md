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

## Second reference: Hooktheory (2026-12-04)
- The owner pasted a Hooktheory clipboard export: 16 bars in G♯ minor, a human transcription. The section
  label and page are not confirmed yet.
  - Decoded progression: Emaj7 | G♯m7 | F♯ | F♯ → D♯7 | Emaj7 | G♯m7 | F♯ | F♯ | Emaj7 | C♯m7 | G♯m7 | F♯ |
    Emaj7 | G♯m7 | F♯ | F♯, then a rest.
- It aligns with excerpt bars 18–33, the chorus from 2:52.6. The basis is recorded in `crosscheck.json`.
  - Its C♯m7 in bar 27 is what the audio measured (the app said E).
  - Its D♯7 at the end of bar 21 matches the audio's D♯ bass.
  - Its closing rest matches the stop at the end of bar 33.
  - The D♯ of Emaj7 is confirmed by the audio in bars 22, 26 and 30.
  - The F♯ of G♯m7 is not confirmed (level medium).
- Hooktheory replaces the app in bars 18–33. The structure is now: bridge 1–16, stop 17, chorus 18–33
  (quiet start in 18–19), outro 34–37.
- Key now **G♯ minor**, from Hooktheory and Essentia; the app showed the relative B major. Spellings are
  identical.
- music.json: 37 chords.
  - 16 verified.
  - 14 approved: app chords by the owner's decision.
  - 7 Hooktheory chords waiting for the owner's OK. Three of them contradict the app:
    - bar 18: Emaj7, app G♯m;
    - bar 21: D♯7 on beats 3–4, app F♯;
    - bar 27: C♯m7, app E.
- Reconstruction v2: audio QA WARNING.
  - clicks: re-entries after the stop at 30.76 s and 59.63 s; both are fast attacks after silence.
  - loop seam: −2.7 dB.
  - All other checks PASS.

## Third reference: piano tutorial for the bridge (2026-12-04)
- The owner sent 4 screenshots (IMG_0511–0514, kept locally) of the YouTube video "Tate McRae - Housewife (Piano
  Tutorial)" (@PianoLoop, falling-note piano video) and wrote "Das sind die bridge Akkorde vom video".
  - Visible: one cycle **E (E G♯ B) | G♯m (G♯ B D♯) | F♯ (F♯ A♯ C♯) | F♯**, then E again. Plain triads in the
    lower part; the upper part is a steady G♯ pulse plus melody notes (not used).
  - No bar lines or time stamp: one bar per chord is read from about 8 eighth-note strokes of the G♯ pulse per
    chord. Probably arranged by hand (not confirmed). Recorded in `analysis/tutorial.json`.
- Placement: 4 cycles from bar 1 (bars 1–16). E falls on bars 1, 5, 9 and 13, where the app and the audio also
  have E. **Assumption to confirm:** the tutorial plays the same cycle in all four rounds.
- Comparison with the app: identical in bars 1–2 and 5–15. Different in:
  - bar 3: F♯ (app G♯m);
  - bar 4: F♯ for the whole bar (app G♯m on beat 1, then F♯);
  - bar 16: F♯ for the whole bar (app G♯m on beats 3–4).
- Audio: the bass in bars 3–4 is A♯, the third of F♯ and not a tone of G♯m. So the app's G♯m was a conflict
  there, the tutorial's F♯ is not (level low: the bass is not the root). Bar 16: F♯ bass, level high.
- Bars 7–8: tutorial and app agree on F♯; the audio bass is B (conflict). They stay approved under the
  owner's decision because both references show the same chord.
- music.json: 35 chords – 15 verified, 10 approved (owner decision), 10 waiting for the owner's OK
  (bridge bars 3, 4, 16 from the tutorial; the 7 Hooktheory chords in the chorus).
- Reconstruction v3: audio QA WARNING (clicks = re-entries after the stops at 30.76 s and 59.63 s; loop seam
  −2.7 dB); all other checks PASS. Comparison videos v3 (INTERN) sent to the owner.

## Owner decision: the video starts at the chorus (2026-12-04)
- The owner wrote: "Okay, ich will das Video doch nur so machen, dass es bei der Chorus anfängt und das soll auch
  schon länger als 1 Minute sein, das Video."
  - From the chorus (2:52.6) to the end of the song is only 20 bars = 36.1 s, and the chorus twice is 57.7 s.
  - So the loop is: chorus (bars 18–33), chorus again (bars 18–33), ending (bars 34–37) = 36 bars = **64.96 s**
    (`lbe arrange housewife --bars 18-33,18-33,34-37`). The end leads back into the start of the chorus. The bridge
    stays in the analysis but is not in the video.
- The owner also wrote: "Und am Ende wechselt das ja nochmal zu C Sharp Moll. Das ist falsch, das bleibt einfach die
  gleiche Chord Progression wie in der Chorus am Ende."
  - Read as: the C♯7 the app showed on beat 4 of bar 35 (the only C♯ chord in the ending). The ending is now the
    chorus phrase **Emaj7 | G♯m7 | F♯ | F♯**, approved by the owner (`analysis/owner_ending.json`).
  - Audio: in bars 36–37 all three tones of F♯ (F♯ A♯ C♯) are among the strongest; the G♯ of the app's G♯m7 was
    not. The bass there reads A♯/D♯, so the level is low (the bass is not the root, but it is not a conflict).
  - The C♯m7 inside the chorus (bar 27 of the excerpt, 3:08.9) is not changed: Hooktheory and the audio (C♯ bass)
    both show it. The owner is asked whether they meant that one.
- music.json revision 3: 32 chords, 64.96 s. 14 verified, 4 approved (the ending), 14 waiting for the owner's OK
  (the Hooktheory chords, now twice each). The bridge decisions (tutorial) are kept in the analysis.
- Reconstruction v4: audio QA WARNING. The clicks are the re-entries after the stop at the end of each chorus,
  at 28.89 s and 57.76 s. The loop seam is now PASS. All other checks PASS.
- Comparison videos v4 (INTERN): the original is cut and joined in the same bar order; its alignment was checked by
  correlating it with the excerpt (1.00, 1.00, 0.996).

## What is needed before approval
1. The owner listens to the v4 comparison. They confirm the chorus as in Hooktheory: bar 1 (Emaj7, the app said
   G♯m), bar 4 (D♯7 on beats 3–4) and bar 10 (C♯m7, 3:08.9; the app said E). Or they name the bars that clash.
2. Explicit approval of the analysis (phase 5), with name.
