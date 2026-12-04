# QA report – housewife (final)

Video: `episodes/housewife/exports/housewife_final.mp4`  
SHA-256: `80b79b19727e021d14ccf890824e23f0242a350e44c6aa4fa7126fa092686bfb`  
Render time: 276.0 s video + 2.3 s mux  
**Overall (tested checks): WARNING** – PASS: 38, WARNING: 3, FAIL: 0, NOT TESTED: 5

| Check | Status | Measured | Threshold | Note |
|---|---|---|---|---|
| Resolution | PASS | 1080x1920 | 1080x1920 |  |
| Frame rate | PASS | 60.0 | 60 |  |
| Frame count | PASS | 3898 | 3898 |  |
| Video codec / pixel format | PASS | h264 yuv420p High | h264 yuv420p |  |
| Video duration vs. audio length | PASS | 64.9667 | 64.9624 s ± 1 frame |  |
| Length in format window 61–70 s (target 66 s) | PASS | 64.97 | 61–70 s |  |
| Audio codec | PASS | aac 48000 Hz 2 ch 320 kb/s | aac 48000 Hz 2 ch |  |
| Audio duration | PASS | 64.966 | 64.9624 s ± 50 ms |  |
| Aspect ratio 9:16, square pixels | PASS | 1080:1920 SAR 1:1 | 9:16, SAR 1:1 |  |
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
| MP4 audio is the approved reconstruction | PASS | 1.0 | > 0.98 normalised correlation |  |
| Integrated loudness after AAC | PASS | -14.02 | -14 ± 1 LUFS |  |
| True peak after AAC | PASS | -2.36 | ≤ -1.0 dBTP | AAC encoding can raise inter-sample peaks above the WAV master |
| Chord label switch frame vs. expected frame | PASS | measured=29, exact=29, maxErrorFrames=0 | 0 frames | 1 changes not measurable (label moves with a layout morph, is hidden, or changes too little); the label logic itself is unit-tested (visual/tests/time.test.ts) |
| Note-onset flash at playhead vs. expected frame | PASS | measured=28, exact=27, maxErrorFrames=1 | ≤ 1 frame (dot snap animation spans several frames) | 2 changes excluded: within 0.7 s of a layout morph (stage moves) or too little contrast |
| Worst-case A/V offset (frame quantisation + label error + MP4 audio offset) | PASS | 16.04 | ≤ 1 frame (16.7 ms) + 2 ms; WARNING ≤ 45 ms | visuals appear on the first frame at or after the audio event (≤ 1 frame late by design); 45 ms = audio-lead detectability in ITU-R BT.1359 |
| Visually empty frames (all frames) | PASS | 0 | 0 | min content ratio 0.0044 |
| Frozen video ≥ 1 s (no pixel changes > 3 levels) | PASS | 0 | 0 | the stage scrolls continuously |
| Last → first frame difference | PASS | 0.802 | ≤ 1.5 × median difference at chord changes (2.274) | the seam is a chord change (F# → Emaj7) |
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
| 1.805 | G#m7 | 109 | 12.16 | 109 | 0 | 62.6 | 109 | 0 | 9.6 |  |
| 3.609 | F# | 217 | 7.64 | 217 | 0 | 48.5 | 217 | 0 | 10.5 |  |
| 6.316 | D#7 | 379 | 0.88 | 379 | 0 | 30.7 | 379 | 0 | 9.9 |  |
| 7.218 | Emaj7 | 434 | 15.29 | 434 | 0 | 61.6 | 434 | 0 | 17.5 |  |
| 9.023 | G#m7 | 542 | 10.78 | 542 | 0 | 61.4 | 542 | 0 | 9.4 |  |
| 10.827 | F# | 650 | 6.27 | 650 | 0 | 48.2 | 650 | 0 | 12.0 |  |
| 14.436 | Emaj7 | 867 | 13.91 | 878 | 11 | 8.8 | 867 | 0 | 10.5 | yes, label moves (not measurable) |
| 16.241 | C#m7 | 975 | 9.4 | 975 | 0 | 111.8 | 975 | 0 | 5.5 |  |
| 18.045 | G#m7 | 1083 | 4.89 | 1083 | 0 | 74.8 | 1083 | 0 | 5.1 |  |
| 19.850 | F# | 1191 | 0.38 | 1191 | 0 | 90.0 | 1191 | 0 | 8.0 |  |
| 21.654 | Emaj7 | 1300 | 12.53 | 1300 | 0 | 102.0 | 1300 | 0 | 10.2 |  |
| 23.459 | G#m7 | 1408 | 8.02 | 1408 | 0 | 111.7 | 1408 | 0 | 5.0 |  |
| 25.263 | F# | 1516 | 3.51 | 1516 | 0 | 91.9 | 1516 | 0 | 8.5 |  |
| 28.872 | Emaj7 | 1733 | 11.15 | 1733 | 0 | 92.1 | 1733 | 0 | 17.0 |  |
| 30.677 | G#m7 | 1841 | 6.64 | 1841 | 0 | 110.9 | 1841 | 0 | 4.9 |  |
| 32.481 | F# | 1949 | 2.13 | 1949 | 0 | 87.6 | 1949 | 0 | 6.1 | yes |
| 35.188 | D#7 | 2112 | 12.03 | 2112 | 0 | 61.3 | 2112 | 0 | 5.9 |  |
| 36.090 | Emaj7 | 2166 | 9.77 | 2166 | 0 | 102.2 | 2166 | 0 | 6.4 |  |
| 37.895 | G#m7 | 2274 | 5.26 | 2274 | 0 | 103.0 | 2274 | 0 | 3.7 |  |
| 39.699 | F# | 2382 | 0.75 | 2382 | 0 | 86.7 | 2382 | 0 | 6.3 |  |
| 43.308 | Emaj7 | 2599 | 8.4 | 2599 | 0 | 91.9 | 2599 | 0 | 7.3 |  |
| 45.113 | C#m7 | 2707 | 3.88 | 2707 | 0 | 100.5 | 2707 | 0 | 3.8 |  |
| 46.917 | G#m7 | 2816 | 16.04 | 2816 | 0 | 62.9 | 2816 | 0 | 4.7 |  |
| 48.722 | F# | 2924 | 11.53 | 2924 | 0 | 93.9 | 2924 | 0 | 7.9 |  |
| 50.526 | Emaj7 | 3032 | 7.02 | 3032 | 0 | 97.0 | 3032 | 0 | 9.7 |  |
| 52.331 | G#m7 | 3140 | 2.51 | 3140 | 0 | 106.7 | 3140 | 0 | 3.7 |  |
| 54.135 | F# | 3249 | 14.66 | 3249 | 0 | 99.3 | 3249 | 0 | 9.5 |  |
| 57.744 | Emaj7 | 3465 | 5.64 | 3465 | 0 | 86.8 | 3465 | 0 | 16.5 |  |
| 59.549 | G#m7 | 3573 | 1.13 | 3573 | 0 | 105.4 | 3574 | 1 | 4.3 |  |
| 61.353 | F# | 3682 | 13.28 | 3682 | 0 | 98.5 | 3682 | 0 | 8.0 |  |

## Contact sheets

- `episodes/housewife/qa/final/contact_sheet_1.png`
- `episodes/housewife/qa/final/contact_sheet_2.png`
- `episodes/housewife/qa/final/contact_sheet_3.png`
