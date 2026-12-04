# QA report – housewife (preview)

Video: `episodes/housewife/exports/housewife_preview.mp4`  
SHA-256: `37a24dac5ff277dbf80ab51cee83875c1495576207e6ff04ed00f2288d3bedf9`  
Render time: 57.5 s video + 2.2 s mux  
**Overall (tested checks): WARNING** – PASS: 38, WARNING: 3, FAIL: 0, NOT TESTED: 5

| Check | Status | Measured | Threshold | Note |
|---|---|---|---|---|
| Resolution | PASS | 540x960 | 540x960 |  |
| Frame rate | PASS | 30.0 | 30 |  |
| Frame count | PASS | 1949 | 1949 |  |
| Video codec / pixel format | PASS | h264 yuv420p High | h264 yuv420p |  |
| Video duration vs. audio length | PASS | 64.9667 | 64.9624 s ± 1 frame |  |
| Length in format window 61–70 s (target 66 s) | PASS | 64.97 | 61–70 s |  |
| Audio codec | PASS | aac 48000 Hz 2 ch 160 kb/s | aac 48000 Hz 2 ch |  |
| Audio duration | PASS | 64.966 | 64.9624 s ± 50 ms |  |
| Aspect ratio 9:16, square pixels | PASS | 540:960 SAR 1:1 | 9:16, SAR 1:1 |  |
| Colour tagging (BT.709, TV range) | PASS | bt709 / tv | bt709 / tv | untagged or full-range video can shift colours on phones |
| moov atom before mdat (fast start) | PASS |  |  |  |
| Full decode without errors (ffmpeg) | PASS | 0 | 0 decoder errors |  |
| music.json schema + semantic validation (names, octaves, bass, inversions, voices) | PASS | 0 | 0 errors |  |
| Video was rendered from the current music.json | PASS | a73628b24df0 | a73628b24df0 |  |
| Chord names + timestamps in the video = music.json | PASS | 32 | 32 identical events |  |
| Analysis approved and unchanged since approval | PASS |  |  |  |
| Quiz rules, comments mode (no options, no reveal, a question, no melody, no scoring, banned phrasing) | PASS | 0 | 0 errors |  |
| No melody voice in the Guess-the-Song audio | WARNING | 1 | 0 | synth voices have no melody, but the original vocals are mixed in from section 1 by the owner's decision (deviation from brief 13.2) |
| Song title / artist spelling, release year, plausibility of wrong answers | NOT TESTED |  |  | needs a human check against reliable sources |
| Correctness of on-screen explanations | NOT TESTED |  |  | captions are generated from the chord functions; wording needs human review |
| MP4 audio offset vs. approved WAV | PASS | 0.0 | |offset| ≤ 2 ms | cross-correlation, first 12 s |
| MP4 audio is the approved reconstruction | PASS | 0.9995 | > 0.98 normalised correlation |  |
| Integrated loudness after AAC | PASS | -14.06 | -14 ± 1 LUFS |  |
| True peak after AAC | PASS | -2.21 | ≤ -1.0 dBTP | AAC encoding can raise inter-sample peaks above the WAV master |
| Chord label switch frame vs. expected frame | PASS | measured=29, exact=29, maxErrorFrames=0 | 0 frames | 1 changes not measurable (label moves with a layout morph, is hidden, or changes too little); the label logic itself is unit-tested (visual/tests/time.test.ts) |
| Note-onset flash at playhead vs. expected frame | PASS | measured=28, exact=25, maxErrorFrames=1 | ≤ 1 frame (dot snap animation spans several frames) | 2 changes excluded: within 0.7 s of a layout morph (stage moves) or too little contrast |
| Worst-case A/V offset (frame quantisation + label error + MP4 audio offset) | PASS | 31.33 | ≤ 1 frame (33.3 ms) + 2 ms; WARNING ≤ 45 ms | visuals appear on the first frame at or after the audio event (≤ 1 frame late by design); 45 ms = audio-lead detectability in ITU-R BT.1359 |
| Visually empty frames (all frames) | PASS | 0 | 0 | min content ratio 0.0045 |
| Frozen video ≥ 1 s (no pixel changes > 3 levels) | PASS | 0 | 0 | the stage scrolls continuously |
| Last → first frame difference | PASS | 1.09 | ≤ 1.5 × median difference at chord changes (2.529) | the seam is a chord change (F# → Emaj7) |
| Bright content in bottom UI band | PASS | 0.0 | < 0.2 % of band pixels | heuristic, not a platform preview |
| Bright content in top UI band | PASS | 0.0 | < 0.2 % of band pixels | heuristic |
| WAV master: clipping | PASS | samplePeakDb=-2.32, clippedSamples=0 |  |  |
| WAV master: truePeak | PASS | dbTP=-2.31, limit=-1.0 |  |  |
| WAV master: loudness | PASS | integratedLufs=-14.0, target=-14.0 |  |  |
| WAV master: dcOffset | PASS | value=2.9e-05 |  |  |
| WAV master: monoCompatibility | PASS | lrCorrelation=0.813, monoLoudnessDeltaDb=-0.56 |  |  |
| WAV master: frequencyBalance | PASS | sub_20_60=0.1746, bass_60_250=0.4166, lowmid_250_1k=0.34, mid_1k_4k=0.0531, high_4k_16k=0.0157 |  |  |
| WAV master: clicks | WARNING | count=1 |  | heuristic HF-burst detector; confirm by listening |
| WAV master: immediateStart | PASS | firstSignalSec=0.0 |  |  |
| WAV master: loopSeam | PASS | seamLevelDeltaDb=0.55, seamMaxStep=0.0662, interiorRange=[-1.08, 25.11], interiorMaxStep=0.2837 |  | seam level change within interior range ± 1 dB; seam max sample step ≤ 1.25 × interior max |
| WAV master: phoneSpeaker | PASS | bassDeficitDb=14.87, threshold=18.0 |  | simulated phone speaker (HPF 250 Hz / LPF 9 kHz); confirm on a real phone |
| Video audio contains original recorded audio | WARNING | original vocals (separated stem) 28.42–64.96 s | none | owner decision recorded in episode.json vocalOverlay; use NOT cleared (Content ID: mute / block / revenue to the rights holder possible) |
| Human visual review of contact sheets and moving video | NOT TESTED |  |  | automated checks cannot judge design quality; review the sheets and the MP4 |
| Upload preview on TikTok / Reels / Shorts | NOT TESTED |  |  | requires the user's accounts |
| Playback on a real phone | NOT TESTED |  |  | no device attached to this session |

## A/V sync per chord change

Expected frame = first frame with t ≥ chord start (quantisation = how much later that frame is than the event).
Contrast = peak / median of the ±0.25 s window. Morph = a layout change moves the stage at this moment.

| t (s) | Chord | Expected | Quant. ms | Label frame | Label error | Label contrast | Onset frame | Onset error | Onset contrast | Morph |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.805 | G#m7 | 55 | 28.82 | 55 | 0 | 64.6 | 55 | 0 | 9.1 |  |
| 3.609 | F# | 109 | 24.31 | 109 | 0 | 55.1 | 109 | 0 | 8.9 |  |
| 6.316 | D#7 | 190 | 17.54 | 190 | 0 | 36.9 | 190 | 0 | 8.3 |  |
| 7.218 | Emaj7 | 217 | 15.29 | 217 | 0 | 62.1 | 217 | 0 | 14.2 |  |
| 9.023 | G#m7 | 271 | 10.78 | 271 | 0 | 59.9 | 271 | 0 | 7.8 |  |
| 10.827 | F# | 325 | 6.27 | 325 | 0 | 46.8 | 325 | 0 | 9.3 |  |
| 14.436 | Emaj7 | 434 | 30.58 | 439 | 5 | 5.1 | 434 | 0 | 7.3 | yes, label moves (not measurable) |
| 16.241 | C#m7 | 488 | 26.07 | 488 | 0 | 105.4 | 488 | 0 | 4.6 |  |
| 18.045 | G#m7 | 542 | 21.55 | 542 | 0 | 59.8 | 542 | 0 | 4.5 |  |
| 19.850 | F# | 596 | 17.04 | 596 | 0 | 94.4 | 596 | 0 | 6.9 |  |
| 21.654 | Emaj7 | 650 | 12.53 | 650 | 0 | 97.6 | 650 | 0 | 6.7 |  |
| 23.459 | G#m7 | 704 | 8.02 | 704 | 0 | 103.9 | 704 | 0 | 3.3 |  |
| 25.263 | F# | 758 | 3.51 | 758 | 0 | 79.3 | 758 | 0 | 6.0 |  |
| 28.872 | Emaj7 | 867 | 27.82 | 867 | 0 | 101.1 | 867 | 0 | 15.5 |  |
| 30.677 | G#m7 | 921 | 23.31 | 921 | 0 | 108.4 | 921 | 0 | 4.0 |  |
| 32.481 | F# | 975 | 18.8 | 975 | 0 | 95.8 | 975 | 0 | 4.6 | yes |
| 35.188 | D#7 | 1056 | 12.03 | 1056 | 0 | 62.1 | 1056 | 0 | 4.5 |  |
| 36.090 | Emaj7 | 1083 | 9.77 | 1083 | 0 | 87.7 | 1083 | 0 | 4.6 |  |
| 37.895 | G#m7 | 1137 | 5.26 | 1137 | 0 | 96.6 | 1138 | 1 | 3.8 |  |
| 39.699 | F# | 1191 | 0.75 | 1191 | 0 | 80.1 | 1192 | 1 | 4.6 |  |
| 43.308 | Emaj7 | 1300 | 25.06 | 1300 | 0 | 104.8 | 1300 | 0 | 6.4 |  |
| 45.113 | C#m7 | 1354 | 20.55 | 1354 | 0 | 105.3 | 1354 | 0 | 4.6 |  |
| 46.917 | G#m7 | 1408 | 16.04 | 1408 | 0 | 58.8 | 1408 | 0 | 3.7 |  |
| 48.722 | F# | 1462 | 11.53 | 1462 | 0 | 88.5 | 1462 | 0 | 5.9 |  |
| 50.526 | Emaj7 | 1516 | 7.02 | 1516 | 0 | 75.1 | 1516 | 0 | 7.0 |  |
| 52.331 | G#m7 | 1570 | 2.51 | 1570 | 0 | 93.1 | 1571 | 1 | 3.9 |  |
| 54.135 | F# | 1625 | 31.33 | 1625 | 0 | 91.6 | 1625 | 0 | 8.9 |  |
| 57.744 | Emaj7 | 1733 | 22.31 | 1733 | 0 | 96.8 | 1733 | 0 | 20.9 |  |
| 59.549 | G#m7 | 1787 | 17.79 | 1787 | 0 | 103.5 | 1787 | 0 | 5.0 |  |
| 61.353 | F# | 1841 | 13.28 | 1841 | 0 | 91.8 | 1841 | 0 | 6.0 |  |

## Contact sheets

- `episodes/housewife/qa/preview/contact_sheet_1.png`
- `episodes/housewife/qa/preview/contact_sheet_2.png`
- `episodes/housewife/qa/preview/contact_sheet_3.png`
