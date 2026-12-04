# QA report – flower-in-a-hurricane (preview)

Video: `episodes/flower-in-a-hurricane/exports/flower-in-a-hurricane_preview.mp4`  
SHA-256: `f5637f5b7dc864d1b66665c9cf895935f47ee704df8d484c4f97992c6d37e782`  
Render time: 60.5 s video + 3.7 s mux  
**Overall (tested checks): WARNING** – PASS: 38, WARNING: 5, FAIL: 0, NOT TESTED: 5

| Check | Status | Measured | Threshold | Note |
|---|---|---|---|---|
| Resolution | PASS | 540x960 | 540x960 |  |
| Frame rate | PASS | 30.0 | 30 |  |
| Frame count | PASS | 1885 | 1885 |  |
| Video codec / pixel format | PASS | h264 yuv420p High | h264 yuv420p |  |
| Video duration vs. audio length | PASS | 62.8333 | 62.8322 s ± 1 frame |  |
| Length in format window 61–70 s (target 66 s) | PASS | 62.83 | 61–70 s |  |
| Audio codec | PASS | aac 48000 Hz 2 ch 161 kb/s | aac 48000 Hz 2 ch |  |
| Audio duration | PASS | 62.833 | 62.8322 s ± 50 ms |  |
| Aspect ratio 9:16, square pixels | PASS | 540:960 SAR 1:1 | 9:16, SAR 1:1 |  |
| Colour tagging (BT.709, TV range) | PASS | bt709 / tv | bt709 / tv | untagged or full-range video can shift colours on phones |
| moov atom before mdat (fast start) | PASS |  |  |  |
| Full decode without errors (ffmpeg) | PASS | 0 | 0 decoder errors |  |
| music.json schema + semantic validation (names, octaves, bass, inversions, voices) | PASS | 0 | 0 errors |  |
| Video was rendered from the current music.json | PASS | d3a6dca7e345 | d3a6dca7e345 |  |
| Chord names + timestamps in the video = music.json | PASS | 38 | 38 identical events |  |
| Analysis approved and unchanged since approval | PASS |  |  |  |
| Quiz rules, comments mode (no options, no reveal, a question, no melody, no scoring, banned phrasing) | PASS | 0 | 0 errors |  |
| No melody voice in the Guess-the-Song audio | WARNING | 1 | 0 | synth voices have no melody, but original stems are mixed in by the owner's decision (riff in s2, s3, s4; band in s3, s4; vocals in s4; deviation from brief 13.2) |
| Song title / artist spelling, release year, plausibility of wrong answers | NOT TESTED |  |  | needs a human check against reliable sources |
| Correctness of on-screen explanations | NOT TESTED |  |  | captions are generated from the chord functions; wording needs human review |
| MP4 audio offset vs. approved WAV | PASS | 0.0 | |offset| ≤ 2 ms | cross-correlation, first 12 s |
| MP4 audio is the approved reconstruction | PASS | 0.9996 | > 0.98 normalised correlation |  |
| Integrated loudness after AAC | PASS | -14.07 | -14 ± 1 LUFS |  |
| True peak after AAC | PASS | -1.1 | ≤ -1.0 dBTP | AAC encoding can raise inter-sample peaks above the WAV master |
| Chord label switch frame vs. expected frame | PASS | measured=31, exact=31, maxErrorFrames=0 | 0 frames | 2 changes not measurable (label moves with a layout morph, is hidden, or changes too little); the label logic itself is unit-tested (visual/tests/time.test.ts) |
| Note-onset flash at playhead vs. expected frame | PASS | measured=30, exact=28, maxErrorFrames=1 | ≤ 1 frame (dot snap animation spans several frames) | 3 changes excluded: within 0.7 s of a layout morph (stage moves) or too little contrast |
| Worst-case A/V offset (frame quantisation + label error + MP4 audio offset) | PASS | 32.47 | ≤ 1 frame (33.3 ms) + 2 ms; WARNING ≤ 45 ms | visuals appear on the first frame at or after the audio event (≤ 1 frame late by design); 45 ms = audio-lead detectability in ITU-R BT.1359 |
| Visually empty frames (all frames) | PASS | 0 | 0 | min content ratio 0.0068 |
| Frozen video ≥ 1 s (no pixel changes > 3 levels) | PASS | 0 | 0 | the stage scrolls continuously |
| Last → first frame difference | PASS | 1.162 | ≤ 1.5 × median difference at chord changes (1.890) | the seam is a chord change (C#m11 → C#m) |
| Bright content in bottom UI band | PASS | 0.0 | < 0.2 % of band pixels | heuristic, not a platform preview |
| Bright content in top UI band | PASS | 0.0 | < 0.2 % of band pixels | heuristic |
| WAV master: clipping | PASS | samplePeakDb=-1.21, clippedSamples=0 |  |  |
| WAV master: truePeak | PASS | dbTP=-1.2, limit=-1.0 |  |  |
| WAV master: loudness | PASS | integratedLufs=-14.0, target=-14.0 |  |  |
| WAV master: dcOffset | PASS | value=1.1e-05 |  |  |
| WAV master: monoCompatibility | PASS | lrCorrelation=0.849, monoLoudnessDeltaDb=-0.49 |  |  |
| WAV master: frequencyBalance | PASS | sub_20_60=0.1185, bass_60_250=0.4367, lowmid_250_1k=0.261, mid_1k_4k=0.1745, high_4k_16k=0.0094 |  |  |
| WAV master: clicks | WARNING | count=1 |  | heuristic HF-burst detector; confirm by listening |
| WAV master: immediateStart | PASS | firstSignalSec=0.0 |  |  |
| WAV master: loopSeam | PASS | seamLevelDeltaDb=6.4, seamMaxStep=0.0985, interiorRange=[1.13, 8.99], interiorMaxStep=0.3081 |  | seam level change within interior range ± 1 dB; seam max sample step ≤ 1.25 × interior max |
| WAV master: phoneSpeaker | PASS | bassDeficitDb=14.04, threshold=18.0 |  | simulated phone speaker (HPF 250 Hz / LPF 9 kHz); confirm on a real phone |
| Video audio contains original recorded audio | WARNING | riff (stems work/stems6/guitar.wav) 15.23–62.83 s | none | owner decision recorded in episode.json originalLayers; use NOT cleared (Content ID: mute / block / revenue to the rights holder possible) |
| Video audio contains original recorded audio | WARNING | band (stems work/stems6/drums.wav, work/stems6/bass.wav, work/stems6/other.wav, work/stems6/piano.wav, work/stems6/guitar.wav) 30.46–62.83 s | none | owner decision recorded in episode.json originalLayers; use NOT cleared (Content ID: mute / block / revenue to the rights holder possible) |
| Video audio contains original recorded audio | WARNING | vocals (stems work/stems6/vocals.wav) 45.58–62.83 s | none | owner decision recorded in episode.json originalLayers; use NOT cleared (Content ID: mute / block / revenue to the rights holder possible) |
| Human visual review of contact sheets and moving video | NOT TESTED |  |  | automated checks cannot judge design quality; review the sheets and the MP4 |
| Upload preview on TikTok / Reels / Shorts | NOT TESTED |  |  | requires the user's accounts |
| Playback on a real phone | NOT TESTED |  |  | no device attached to this session |

## A/V sync per chord change

Expected frame = first frame with t ≥ chord start (quantisation = how much later that frame is than the event).
Contrast = peak / median of the ±0.25 s window. Morph = a layout change moves the stage at this moment.

| t (s) | Chord | Expected | Quant. ms | Label frame | Label error | Label contrast | Onset frame | Onset error | Onset contrast | Morph |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.714 | C#m11 | 22 | 19.33 | 22 | 0 | 54.0 | 22 | 0 | 20.2 |  |
| 4.522 | Amaj7/C# | 136 | 11.32 | 136 | 0 | 84.0 | 136 | 0 | 14.9 |  |
| 7.616 | C#m | 229 | 17.31 | 229 | 0 | 103.6 | 229 | 0 | 20.0 |  |
| 8.330 | C#m11 | 250 | 3.31 | 250 | 0 | 46.5 | 250 | 0 | 15.5 |  |
| 11.424 | A | 343 | 9.3 | 343 | 0 | 53.8 | 343 | 0 | 6.1 |  |
| 12.138 | B | 365 | 28.63 | 365 | 0 | 12.8 | 365 | 0 | 8.6 |  |
| 12.852 | F# | 386 | 14.62 | 386 | 0 | 24.0 | 386 | 0 | 5.8 |  |
| 15.232 | C#m | 457 | 1.28 | 464 | 7 | 5.5 | 458 | 1 | 4.1 | yes, label moves (not measurable) |
| 15.946 | C#m11 | 479 | 20.61 | 479 | 0 | 61.3 | 479 | 0 | 4.2 |  |
| 19.754 | Amaj7/C# | 593 | 12.6 | 593 | 0 | 156.0 | 593 | 0 | 4.0 |  |
| 22.848 | C#m | 686 | 18.59 | 686 | 0 | 185.9 | 686 | 0 | 3.7 |  |
| 23.562 | C#m11 | 707 | 4.59 | 707 | 0 | 76.7 | 708 | 1 | 3.6 |  |
| 26.656 | A | 800 | 10.58 | 800 | 0 | 102.4 | 800 | 0 | 4.9 |  |
| 27.370 | B | 822 | 29.91 | 822 | 0 | 29.6 | 822 | 0 | 9.2 |  |
| 28.084 | F# | 843 | 15.91 | 843 | 0 | 51.0 | 843 | 0 | 4.8 |  |
| 30.464 | C#m | 914 | 2.56 | 914 | 0 | 65.7 | 915 | 1 | 3.7 | yes |
| 31.178 | C#m11 | 936 | 21.9 | 936 | 0 | 86.2 | 936 | 0 | 4.7 |  |
| 34.986 | Amaj7/C# | 1050 | 13.88 | 1050 | 0 | 148.4 | 1050 | 0 | 5.1 |  |
| 38.080 | C#m | 1143 | 19.87 | 1143 | 0 | 176.0 | 1143 | 0 | 4.9 |  |
| 38.794 | C#m11 | 1164 | 5.87 | 1164 | 0 | 84.4 | 1164 | 0 | 4.0 |  |
| 41.888 | A | 1257 | 11.86 | 1257 | 0 | 93.7 | 1257 | 0 | 4.7 |  |
| 42.602 | B | 1279 | 31.19 | 1279 | 0 | 24.2 | 1279 | 0 | 6.7 |  |
| 43.316 | F# | 1300 | 17.19 | 1300 | 0 | 39.3 | 1300 | 0 | 4.4 |  |
| 45.696 | C#m | 1371 | 3.85 | 1371 | 0 | 55.8 | 1372 | 1 | 3.8 |  |
| 46.410 | C#m11 | 1393 | 23.18 | 1393 | 0 | 95.2 | 1393 | 0 | 5.7 |  |
| 50.218 | Amaj7/C# | 1507 | 15.17 | 1507 | 0 | 151.9 | 1507 | 0 | 5.2 |  |
| 53.312 | C#m | 1600 | 21.16 | 1600 | 0 | 188.0 | 1600 | 0 | 4.5 |  |
| 54.026 | C#m11 | 1621 | 7.15 | 1621 | 0 | 85.6 | 1621 | 0 | 4.7 |  |
| 57.120 | A | 1714 | 13.14 | 1714 | 0 | 98.1 | 1714 | 0 | 5.0 |  |
| 57.834 | B | 1736 | 32.47 | 1736 | 0 | 29.0 | 1736 | 0 | 9.8 |  |
| 58.548 | F# | 1757 | 18.47 | 1757 | 0 | 41.7 | 1757 | 0 | 4.8 |  |
| 60.928 | C#m | 1828 | 5.13 | 1828 | 0 | 13.9 | 1829 | 1 | 3.4 | yes, label moves (not measurable) |
| 61.642 | C#m11 | 1850 | 24.46 | 1850 | 0 | 26.3 | 1850 | 0 | 12.4 |  |

## Contact sheets

- `episodes/flower-in-a-hurricane/qa/preview/contact_sheet_1.png`
- `episodes/flower-in-a-hurricane/qa/preview/contact_sheet_2.png`
- `episodes/flower-in-a-hurricane/qa/preview/contact_sheet_3.png`
