# QA report – test-backdoor-loop (final)

Video: `episodes/test-backdoor-loop/exports/test-backdoor-loop_final.mp4`  
SHA-256: `6240b8647553dddb81cb06b69b21dc3e242883e5a55e6ffe8ebeeae349970756`  
Render time: 345.2 s video + 2.2 s mux  
**Overall (tested checks): PASS** – PASS: 39, WARNING: 0, FAIL: 0, NOT TESTED: 5

| Check | Status | Measured | Threshold | Note |
|---|---|---|---|---|
| Resolution | PASS | 1080x1920 | 1080x1920 |  |
| Frame rate | PASS | 60.0 | 60 |  |
| Frame count | PASS | 4000 | 4000 |  |
| Video codec / pixel format | PASS | h264 yuv420p High | h264 yuv420p |  |
| Video duration vs. audio length | PASS | 66.6667 | 66.6667 s ± 1 frame |  |
| Length in format window 61–70 s (target 66 s) | PASS | 66.67 | 61–70 s |  |
| Audio codec | PASS | aac 48000 Hz 2 ch 320 kb/s | aac 48000 Hz 2 ch |  |
| Audio duration | PASS | 66.666 | 66.6667 s ± 50 ms |  |
| Aspect ratio 9:16, square pixels | PASS | 1080:1920 SAR 1:1 | 9:16, SAR 1:1 |  |
| Colour tagging (BT.709, TV range) | PASS | bt709 / tv | bt709 / tv | untagged or full-range video can shift colours on phones |
| moov atom before mdat (fast start) | PASS |  |  |  |
| Full decode without errors (ffmpeg) | PASS | 0 | 0 decoder errors |  |
| music.json schema + semantic validation (names, octaves, bass, inversions, voices) | PASS | 0 | 0 errors |  |
| Video was rendered from the current music.json | PASS | e2539ca08ffd | e2539ca08ffd |  |
| Chord names + timestamps in the video = music.json | PASS | 22 | 22 identical events |  |
| Quiz rules (2–4 options, one correct, reveal 10–15 s, no melody, no scoring, banned phrasing) | PASS | 0 | 0 errors |  |
| No melody voice in the Guess-the-Song audio | PASS | 0 | 0 |  |
| Song title / artist spelling, release year, plausibility of wrong answers | NOT TESTED |  |  | internal test uses fake labels |
| Correctness of on-screen explanations | NOT TESTED |  |  | captions are generated from the chord functions; wording needs human review |
| MP4 audio offset vs. approved WAV | PASS | 0.0 | |offset| ≤ 2 ms | cross-correlation, first 12 s |
| MP4 audio is the approved reconstruction | PASS | 1.0 | > 0.98 normalised correlation |  |
| Integrated loudness after AAC | PASS | -14.01 | -14 ± 1 LUFS |  |
| True peak after AAC | PASS | -3.96 | ≤ -1.0 dBTP | AAC encoding can raise inter-sample peaks above the WAV master |
| Chord label switch frame vs. expected frame | PASS | measured=20, exact=20, maxErrorFrames=0 | 0 frames | 1 changes not measurable (label moves with a layout morph, is hidden, or changes too little); the label logic itself is unit-tested (visual/tests/time.test.ts) |
| Note-onset flash at playhead vs. expected frame | PASS | measured=18, exact=15, maxErrorFrames=1 | ≤ 1 frame (dot snap animation spans several frames) | 3 changes excluded: within 0.7 s of a layout morph (stage moves) or too little contrast |
| Worst-case A/V offset (frame quantisation + label error + MP4 audio offset) | PASS | 0.0 | ≤ 1 frame (16.7 ms) + 2 ms; WARNING ≤ 45 ms | visuals appear on the first frame at or after the audio event (≤ 1 frame late by design); 45 ms = audio-lead detectability in ITU-R BT.1359 |
| Visually empty frames (all frames) | PASS | 0 | 0 | min content ratio 0.0093 |
| Frozen video ≥ 1 s (no pixel changes > 3 levels) | PASS | 0 | 0 | the stage scrolls continuously |
| Last → first frame difference | PASS | 0.856 | ≤ 1.5 × median difference at chord changes (2.161) | the seam is a chord change (Bb9 → Cmaj7) |
| Bright content in bottom UI band | PASS | 0.0 | < 0.2 % of band pixels | heuristic, not a platform preview |
| Bright content in top UI band | PASS | 0.0 | < 0.2 % of band pixels | internal-test marker rows excluded (never published) |
| WAV master: clipping | PASS | samplePeakDb=-3.96, clippedSamples=0 |  |  |
| WAV master: truePeak | PASS | dbTP=-3.95, limit=-1.0 |  |  |
| WAV master: loudness | PASS | integratedLufs=-14.0, target=-14.0 |  |  |
| WAV master: dcOffset | PASS | value=0.000101 |  |  |
| WAV master: monoCompatibility | PASS | lrCorrelation=0.643, monoLoudnessDeltaDb=-1.17 |  |  |
| WAV master: frequencyBalance | PASS | sub_20_60=0.1411, bass_60_250=0.5757, lowmid_250_1k=0.226, mid_1k_4k=0.0561, high_4k_16k=0.0011 |  |  |
| WAV master: clicks | PASS | count=0 |  | heuristic HF-burst detector; confirm by listening |
| WAV master: immediateStart | PASS | firstSignalSec=0.0 |  |  |
| WAV master: loopSeam | PASS | seamLevelDeltaDb=2.88, seamMaxStep=0.0597, interiorRange=[-0.55, 3.07], interiorMaxStep=0.0757 |  | seam level change within interior range ± 1 dB; seam max sample step ≤ 1.25 × interior max |
| WAV master: phoneSpeaker | PASS | bassDeficitDb=9.04, threshold=18.0 |  | simulated phone speaker (HPF 250 Hz / LPF 9 kHz); confirm on a real phone |
| Human visual review of contact sheets and moving video | NOT TESTED |  |  | automated checks cannot judge design quality; review the sheets and the MP4 |
| Upload preview on TikTok / Reels / Shorts | NOT TESTED |  |  | requires the user's accounts |
| Playback on a real phone | NOT TESTED |  |  | no device attached to this session |

## A/V sync per chord change

Expected frame = first frame with t ≥ chord start (quantisation = how much later that frame is than the event).
Contrast = peak / median of the ±0.25 s window. Morph = a layout change moves the stage at this moment.

| t (s) | Chord | Expected | Quant. ms | Label frame | Label error | Label contrast | Onset frame | Onset error | Onset contrast | Morph |
|---|---|---|---|---|---|---|---|---|---|---|
| 3.333 | Am7 | 200 | 0.0 | 200 | 0 | 47.1 | 215 | 15 | 5.6 | yes |
| 6.667 | Dm9 | 400 | -0.0 | 400 | 0 | 43.0 | 400 | 0 | 12.7 |  |
| 10.000 | G7sus4 | 600 | 0.0 | 600 | 0 | 67.9 | 600 | 0 | 23.1 |  |
| 11.667 | G7 | 700 | -0.0 | 700 | 0 | 64.4 | 700 | 0 | 31.7 |  |
| 13.333 | C/E | 800 | 0.0 | 800 | 0 | 35.1 | 800 | 0 | 33.9 |  |
| 16.667 | Fmaj7 | 1000 | -0.0 | 1013 | 13 | 6.5 | 1000 | 0 | 7.1 | yes, label moves (not measurable) |
| 20.000 | Fm6 | 1200 | 0.0 | 1200 | 0 | 109.2 | 1200 | 0 | 6.8 |  |
| 23.333 | Bb9 | 1400 | 0.0 | 1400 | 0 | 85.1 | 1401 | 1 | 3.8 |  |
| 26.667 | Cmaj7 | 1600 | -0.0 | 1600 | 0 | 108.0 | 1600 | 0 | 6.7 |  |
| 30.000 | Am7 | 1800 | 0.0 | 1800 | 0 | 109.0 | 1800 | 0 | 4.9 |  |
| 33.333 | Dm9 | 2000 | 0.0 | 2000 | 0 | 76.4 | 2001 | 1 | 3.2 | yes |
| 36.667 | G7sus4 | 2200 | -0.0 | 2200 | 0 | 121.1 | 2200 | 0 | 5.2 |  |
| 38.333 | G7 | 2300 | 0.0 | 2300 | 0 | 122.2 | 2300 | 0 | 5.5 |  |
| 40.000 | C/E | 2400 | 0.0 | 2400 | 0 | 60.1 | 2400 | 0 | 5.2 |  |
| 43.333 | Fmaj7 | 2600 | 0.0 | 2600 | 0 | 94.4 | 2600 | 0 | 4.5 |  |
| 46.667 | Fm6 | 2800 | -0.0 | 2800 | 0 | 99.2 | 2800 | 0 | 5.8 |  |
| 50.000 | Bb9 | 3000 | 0.0 | 3000 | 0 | 75.3 | 3001 | 1 | 3.1 |  |
| 53.333 | C/E | 3200 | 0.0 | 3200 | 0 | 74.9 | 3200 | 0 | 5.8 |  |
| 56.667 | Fmaj7 | 3400 | -0.0 | 3400 | 0 | 100.7 | 3400 | 0 | 5.1 |  |
| 60.000 | Fm6 | 3600 | 0.0 | 3600 | 0 | 105.1 | 3600 | 0 | 4.3 |  |
| 63.333 | Bb9 | 3800 | 0.0 | 3800 | 0 | 99.4 | 3801 | 1 | 3.6 |  |

## Contact sheets

- `episodes/test-backdoor-loop/qa/final/contact_sheet_1.png`
- `episodes/test-backdoor-loop/qa/final/contact_sheet_2.png`
