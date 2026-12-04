# QA report – flower-in-a-hurricane (final)

Video: `episodes/flower-in-a-hurricane/exports/flower-in-a-hurricane_final.mp4`  
SHA-256: `4da9b2c520e66ca2fa943f1e19504c256c2475f700f7bce36b46c53f1f9877e3`  
Render time: 240.7 s video + 3.2 s mux  
**Overall (tested checks): WARNING** – PASS: 39, WARNING: 4, FAIL: 0, NOT TESTED: 5

| Check | Status | Measured | Threshold | Note |
|---|---|---|---|---|
| Resolution | PASS | 1080x1920 | 1080x1920 |  |
| Frame rate | PASS | 60.0 | 60 |  |
| Frame count | PASS | 3770 | 3770 |  |
| Video codec / pixel format | PASS | h264 yuv420p High | h264 yuv420p |  |
| Video duration vs. audio length | PASS | 62.8333 | 62.8322 s ± 1 frame |  |
| Length in format window 61–70 s (target 66 s) | PASS | 62.83 | 61–70 s |  |
| Audio codec | PASS | aac 48000 Hz 2 ch 327 kb/s | aac 48000 Hz 2 ch |  |
| Audio duration | PASS | 62.833 | 62.8322 s ± 50 ms |  |
| Aspect ratio 9:16, square pixels | PASS | 1080:1920 SAR 1:1 | 9:16, SAR 1:1 |  |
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
| MP4 audio is the approved reconstruction | PASS | 1.0 | > 0.98 normalised correlation |  |
| Integrated loudness after AAC | PASS | -14.03 | -14 ± 1 LUFS |  |
| True peak after AAC | PASS | -1.2 | ≤ -1.0 dBTP | AAC encoding can raise inter-sample peaks above the WAV master |
| Chord label switch frame vs. expected frame | PASS | measured=31, exact=31, maxErrorFrames=0 | 0 frames | 2 changes not measurable (label moves with a layout morph, is hidden, or changes too little); the label logic itself is unit-tested (visual/tests/time.test.ts) |
| Note-onset flash at playhead vs. expected frame | PASS | measured=30, exact=30, maxErrorFrames=0 | ≤ 1 frame (dot snap animation spans several frames) | 3 changes excluded: within 0.7 s of a layout morph (stage moves) or too little contrast |
| Worst-case A/V offset (frame quantisation + label error + MP4 audio offset) | PASS | 15.91 | ≤ 1 frame (16.7 ms) + 2 ms; WARNING ≤ 45 ms | visuals appear on the first frame at or after the audio event (≤ 1 frame late by design); 45 ms = audio-lead detectability in ITU-R BT.1359 |
| Visually empty frames (all frames) | PASS | 0 | 0 | min content ratio 0.0063 |
| Frozen video ≥ 1 s (no pixel changes > 3 levels) | PASS | 0 | 0 | the stage scrolls continuously |
| Last → first frame difference | PASS | 0.844 | ≤ 1.5 × median difference at chord changes (1.786) | the seam is a chord change (C#m11 → C#m) |
| Bright content in bottom UI band | PASS | 0.0 | < 0.2 % of band pixels | heuristic, not a platform preview |
| Bright content in top UI band | PASS | 0.0 | < 0.2 % of band pixels | heuristic |
| WAV master: clipping | PASS | samplePeakDb=-1.21, clippedSamples=0 |  |  |
| WAV master: truePeak | PASS | dbTP=-1.2, limit=-1.0 |  |  |
| WAV master: loudness | PASS | integratedLufs=-14.0, target=-14.0 |  |  |
| WAV master: dcOffset | PASS | value=9e-06 |  |  |
| WAV master: monoCompatibility | PASS | lrCorrelation=0.677, monoLoudnessDeltaDb=-1.25 |  |  |
| WAV master: frequencyBalance | PASS | sub_20_60=0.14, bass_60_250=0.498, lowmid_250_1k=0.1697, mid_1k_4k=0.1776, high_4k_16k=0.0147 |  |  |
| WAV master: clicks | PASS | count=0 |  | heuristic HF-burst detector; confirm by listening |
| WAV master: immediateStart | PASS | firstSignalSec=0.0 |  |  |
| WAV master: loopSeam | PASS | seamLevelDeltaDb=4.1, seamMaxStep=0.099, interiorRange=[-0.04, 10.08], interiorMaxStep=0.3193 |  | seam level change within interior range ± 1 dB; seam max sample step ≤ 1.25 × interior max |
| WAV master: phoneSpeaker | PASS | bassDeficitDb=15.94, threshold=18.0 |  | simulated phone speaker (HPF 250 Hz / LPF 9 kHz); confirm on a real phone |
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
| 0.714 | C#m11 | 43 | 2.66 | 43 | 0 | 46.7 | 43 | 0 | 23.4 |  |
| 4.522 | Amaj7/C# | 272 | 11.32 | 272 | 0 | 83.5 | 272 | 0 | 20.8 |  |
| 7.616 | C#m | 457 | 0.64 | 457 | 0 | 87.6 | 457 | 0 | 16.7 |  |
| 8.330 | C#m11 | 500 | 3.31 | 500 | 0 | 46.9 | 500 | 0 | 19.1 |  |
| 11.424 | A | 686 | 9.3 | 686 | 0 | 52.8 | 686 | 0 | 8.2 |  |
| 12.138 | B | 729 | 11.96 | 729 | 0 | 12.4 | 729 | 0 | 12.8 |  |
| 12.852 | F# | 772 | 14.62 | 772 | 0 | 24.1 | 772 | 0 | 8.4 |  |
| 15.232 | C#m | 914 | 1.28 | 926 | 12 | 5.9 | 914 | 0 | 6.2 | yes, label moves (not measurable) |
| 15.946 | C#m11 | 957 | 3.95 | 957 | 0 | 64.5 | 957 | 0 | 5.4 |  |
| 19.754 | Amaj7/C# | 1186 | 12.6 | 1186 | 0 | 155.5 | 1186 | 0 | 6.4 |  |
| 22.848 | C#m | 1371 | 1.92 | 1371 | 0 | 168.3 | 1371 | 0 | 5.1 |  |
| 23.562 | C#m11 | 1414 | 4.59 | 1414 | 0 | 87.6 | 1414 | 0 | 6.4 |  |
| 26.656 | A | 1600 | 10.58 | 1600 | 0 | 102.7 | 1600 | 0 | 6.8 |  |
| 27.370 | B | 1643 | 13.24 | 1643 | 0 | 28.3 | 1643 | 0 | 11.0 |  |
| 28.084 | F# | 1686 | 15.91 | 1686 | 0 | 51.6 | 1686 | 0 | 7.3 |  |
| 30.464 | C#m | 1828 | 2.56 | 1828 | 0 | 67.7 | 1828 | 0 | 4.9 | yes |
| 31.178 | C#m11 | 1871 | 5.23 | 1871 | 0 | 84.9 | 1871 | 0 | 6.2 |  |
| 34.986 | Amaj7/C# | 2100 | 13.88 | 2100 | 0 | 150.0 | 2100 | 0 | 6.6 |  |
| 38.080 | C#m | 2285 | 3.21 | 2285 | 0 | 161.4 | 2285 | 0 | 4.5 |  |
| 38.794 | C#m11 | 2328 | 5.87 | 2328 | 0 | 86.3 | 2328 | 0 | 5.8 |  |
| 41.888 | A | 2514 | 11.86 | 2514 | 0 | 98.5 | 2514 | 0 | 5.8 |  |
| 42.602 | B | 2557 | 14.52 | 2557 | 0 | 23.2 | 2557 | 0 | 8.0 |  |
| 43.316 | F# | 2599 | 0.52 | 2599 | 0 | 37.0 | 2599 | 0 | 4.4 |  |
| 45.696 | C#m | 2742 | 3.85 | 2742 | 0 | 59.7 | 2742 | 0 | 5.2 |  |
| 46.410 | C#m11 | 2785 | 6.51 | 2785 | 0 | 89.4 | 2785 | 0 | 7.6 |  |
| 50.218 | Amaj7/C# | 3014 | 15.17 | 3014 | 0 | 157.1 | 3014 | 0 | 7.3 |  |
| 53.312 | C#m | 3199 | 4.49 | 3199 | 0 | 172.2 | 3199 | 0 | 5.0 |  |
| 54.026 | C#m11 | 3242 | 7.15 | 3242 | 0 | 90.0 | 3242 | 0 | 7.0 |  |
| 57.120 | A | 3428 | 13.14 | 3428 | 0 | 103.3 | 3428 | 0 | 6.2 |  |
| 57.834 | B | 3471 | 15.81 | 3471 | 0 | 28.8 | 3471 | 0 | 10.9 |  |
| 58.548 | F# | 3513 | 1.8 | 3513 | 0 | 45.9 | 3513 | 0 | 4.8 |  |
| 60.928 | C#m | 3656 | 5.13 | 3656 | 0 | 15.2 | 3656 | 0 | 4.5 | yes, label moves (not measurable) |
| 61.642 | C#m11 | 3699 | 7.8 | 3699 | 0 | 45.2 | 3699 | 0 | 21.2 |  |

## Contact sheets

- `episodes/flower-in-a-hurricane/qa/final/contact_sheet_1.png`
- `episodes/flower-in-a-hurricane/qa/final/contact_sheet_2.png`
- `episodes/flower-in-a-hurricane/qa/final/contact_sheet_3.png`
