# Test results (§26, §30)

Session of 2026-12-04, cloud container (4 vCPU, no GPU). Statuses: **PASS** (ran and met the
threshold) · **WARNING** · **FAIL** · **NOT TESTED** (did not run – never counted as passed).
Every number below was measured in this session; re-run with the commands given.

## 1. Summary

| Area | Status | Evidence |
|---|---|---|
| Python unit tests (`python -m pytest`) | PASS | 51 passed |
| TypeScript unit tests (`npm test`) | PASS | 11 passed |
| TypeScript typecheck (`npm run typecheck`) | PASS | 0 errors |
| Internal test episode, preview 540×960@30 – render + QA | PASS | 39 PASS, 0 WARNING, 0 FAIL, 5 NOT TESTED |
| Internal test episode, final 1080×1920@60 – render + QA | PASS | 39 PASS, 0 WARNING, 0 FAIL, 5 NOT TESTED |
| Delivery package (`lbe package`) | PASS | `exports/test-backdoor-loop/` |
| Visual review by Claude (contact sheets + frame strips) | PASS after fixes | 4 visual defects found and fixed, see § 4 |
| Analysis benchmark (synthetic audio) | __BENCH_STATUS__ | see § 5 |
| Real-episode workflow smoke test (new → import → analyze → approval gates) | PASS after 7 fixes | see § 6 |
| `scripts/setup.sh` | __SETUP_STATUS__ | see § 7 |
| Reference-video tool on a synthetic clip | PASS | direction correct, speed −80 vs. 75 px/s |
| Owner's visual + listening review | NOT TESTED | needs the owner (phase 9) |
| Upload preview on TikTok / Reels / Shorts | NOT TESTED | needs the owner's accounts |
| Playback on a real phone | NOT TESTED | no device attached |
| GitHub Actions workflow `render-test.yml` | NOT TESTED | never triggered |
| Formats B–F | NOT TESTED | no storyboard templates yet |
| Analysis of a real song | NOT TESTED | no song chosen yet |
| Demucs stem separation | NOT TESTED | blocked hosts (see TECH_EVALUATION) |

## 2. Unit tests

**Python (51 tests, `tests/`)** – theory (note parsing, accidentals, chord pitch classes, slash
chords, inversions, borrowed chords, secondary dominants); schema + semantic validation
(calibrated confidence, unknown classification, overlapping chords, wrong bass, two notes in one
voice all rejected; committed test music valid; build deterministic); voice leading (bass lowest
and = chord bass, essential tones present, four upper voices with small moves, common tones tied,
bass re-struck every chord, one note per voice); timing (6-decimal events not late, events
between frames on the next frame, max lag one frame, 66.666667 s = 4000 frames at 60 fps, audio
sample positions); quiz (valid test quiz; two correct answers, five options, banned phrasing,
melody/scoring flags rejected); render rules (real episode needs analysis approval, changed
music invalidates approval, final needs preview approval, safe zone + manifest basics); audio
(master hits −14 LUFS / −1 dBTP, click detector, sample-accurate note starts, compressor time
constants in real time); QA label regions match `layout.ts`.

**TypeScript (11 tests, `visual/tests/`)** – frame/time mapping (6-decimal event on its exact
frame, never early, ≤ 1 frame late); pitch map (strictly monotonic, notes inside the stage,
MIDI names); note-label layout (order, minimum gap, displaced flag); every layout inside the
master safe zone; captions and quiz rows above the watermark.

## 3. Internal test episode `test-backdoor-loop`

Authored 8-bar backdoor-cadence loop in C major (`authored_test_data`), 72 BPM, 66.667 s,
Guess-the-Song template with fake answers "Test Loop A–D" and a visible internal-test marker.

### Render times (measured)
| Preset | Frames | Video render | Mux |
|---|---|---|---|
| preview 540×960@30 | 2000 | 54.2 s | 2.1 s |
| final 1080×1920@60 | 4000 | 283.4 s | 2.2 s |

### QA on the delivered MP4 (final)
| Check | Status | Measured | Threshold |
|---|---|---|---|
| Resolution | PASS | 1080x1920 | 1080x1920 |
| Frame rate | PASS | 60.0 | 60 |
| Frame count | PASS | 4000 | 4000 |
| Video codec / pixel format | PASS | h264 yuv420p High | h264 yuv420p |
| Video duration vs. audio length | PASS | 66.6667 | 66.6667 s ± 1 frame |
| Length in format window 61–70 s (target 66 s) | PASS | 66.67 | 61–70 s |
| Audio codec | PASS | aac 48000 Hz 2 ch 320 kb/s | aac 48000 Hz 2 ch |
| Audio duration | PASS | 66.666 | 66.6667 s ± 50 ms |
| Aspect ratio 9:16, square pixels | PASS | 1080:1920 SAR 1:1 | 9:16, SAR 1:1 |
| Colour tagging (BT.709, TV range) | PASS | bt709 / tv | bt709 / tv |
| moov atom before mdat (fast start) | PASS |  |  |
| Full decode without errors (ffmpeg) | PASS | 0 | 0 decoder errors |
| music.json schema + semantic validation (names, octaves, bass, inversions, voices) | PASS | 0 | 0 errors |
| Video was rendered from the current music.json | PASS | e2539ca08ffd | e2539ca08ffd |
| Chord names + timestamps in the video = music.json | PASS | 22 | 22 identical events |
| Quiz rules (2–4 options, one correct, reveal 10–15 s, no melody, no scoring, banned phrasing) | PASS | 0 | 0 errors |
| No melody voice in the Guess-the-Song audio | PASS | 0 | 0 |
| Song title / artist spelling, release year, plausibility of wrong answers | NOT TESTED |  |  |
| Correctness of on-screen explanations | NOT TESTED |  |  |
| MP4 audio offset vs. approved WAV | PASS | 0.0 | |offset| ≤ 2 ms |
| MP4 audio is the approved reconstruction | PASS | 1.0 | > 0.98 normalised correlation |
| Integrated loudness after AAC | PASS | -14.01 | -14 ± 1 LUFS |
| True peak after AAC | PASS | -3.96 | ≤ -1.0 dBTP |
| Chord label switch frame vs. expected frame | PASS | measured=20, exact=20, maxErrorFrames=0 | 0 frames |
| Note-onset flash at playhead vs. expected frame | PASS | measured=18, exact=15, maxErrorFrames=1 | ≤ 1 frame (dot snap animation spans several frames) |
| Worst-case A/V offset (frame quantisation + label error + MP4 audio offset) | PASS | 0.0 | ≤ 1 frame (16.7 ms) + 2 ms; WARNING ≤ 45 ms |
| Visually empty frames (all frames) | PASS | 0 | 0 |
| Frozen video ≥ 1 s (no pixel changes > 3 levels) | PASS | 0 | 0 |
| Last → first frame difference | PASS | 0.855 | ≤ 1.5 × median difference at chord changes (2.161) |
| Bright content in bottom UI band | PASS | 0.0 | < 0.2 % of band pixels |
| Bright content in top UI band | PASS | 0.0 | < 0.2 % of band pixels |
| WAV master: clipping | PASS | samplePeakDb=-3.96, clippedSamples=0 |  |
| WAV master: truePeak | PASS | dbTP=-3.95, limit=-1.0 |  |
| WAV master: loudness | PASS | integratedLufs=-14.0, target=-14.0 |  |
| WAV master: dcOffset | PASS | value=0.000101 |  |
| WAV master: monoCompatibility | PASS | lrCorrelation=0.643, monoLoudnessDeltaDb=-1.17 |  |
| WAV master: frequencyBalance | PASS | sub_20_60=0.1411, bass_60_250=0.5757, lowmid_250_1k=0.226, mid_1k_4k=0.0561, high_4k_16k=0.0011 |  |
| WAV master: clicks | PASS | count=0 |  |
| WAV master: immediateStart | PASS | firstSignalSec=0.0 |  |
| WAV master: loopSeam | PASS | seamLevelDeltaDb=2.88, seamMaxStep=0.0597, interiorRange=[-0.55, 3.07], interiorMaxStep=0.0757 |  |
| WAV master: phoneSpeaker | PASS | bassDeficitDb=9.04, threshold=18.0 |  |
| Human visual review of contact sheets and moving video | NOT TESTED |  |  |
| Upload preview on TikTok / Reels / Shorts | NOT TESTED |  |  |
| Playback on a real phone | NOT TESTED |  |  |

Full reports: `episodes/test-backdoor-loop/qa/{preview,final}/qa-report.md` (with the per-chord
A/V table) and contact sheets in the same folders.

## 4. Visual review (Claude, from the rendered MP4s)

Reviewed: both contact sheets of the final, consecutive-frame strips around chord changes,
glides, the reveal → breakdown scene change and the loop seam (last 4 → first 4 frames).

| Finding | Status |
|---|---|
| Loop seam: frame 3999 (B♭9) continues into frame 0 (Cmaj7) without a jump; lines and dots continuous | OK |
| Glides: line and dot share one curve on every frame (Am7 → Dm9, 50 ms steps) | OK |
| Quiz options and the first caption overlapped for ≈ 0.3 s at the reveal → breakdown change | fixed: overlays fade out in 0.25 s, caption waits |
| Reveal title vanished in one frame at the end of the reveal scene | fixed: 0.25 s fade-out |
| Chord-timeline names, common-tone rings and movement labels popped in instantly and slid through the moving chord label during a layout morph | fixed: they cross-fade, and during a morph incoming overlays wait 0.3 s (out → move → in) |
| Octave label C3 sat inside the compressed bass/upper gap, on the axis-break mark (cover image) | fixed: no grid lines inside the compressed gap |
| Chord change at 16.667 s checked by hand (frame 499 C/E, frame 500 Fmaj7) because the morph makes it unmeasurable automatically | OK, frame-exact |

A QA measurement weakness was found on the way: fading hook text shares the big-label region
and was briefly mistaken for the label switch (reported a false 4-frame error). QA now measures
the label only in the region where the active layout draws it, and reports changes during which
the label moves with a morph as "not measurable" instead of counting them.

## 5. Analysis benchmark (synthetic audio with known ground truth)

`lbe benchmark` renders four authored progressions with our own sound engine (different keys,
tempi, presets, inversions and colour chords, with drums) and runs the full analysis +
verification pipeline. Synthetic, vocal-free audio is far easier than a real mix: **these numbers
are an upper bound, not a promise for real songs.**

__BENCH__

## 6. Real-episode workflow smoke test
Real-song path exercised end to end on synthetic audio from our own engine (the test loop's
reconstruction WAV – no copyrighted material): `lbe new` → `lbe import --start 0 --end 13.333`
→ `lbe analyze` → `lbe status` → `lbe build` → `lbe audio` → `lbe storyboard` → `lbe render`.
The episode was deleted afterwards.

**Bugs found and fixed by this test** (they would have stopped the first real song):

| Bug | Fix |
|---|---|
| `lbe analyze` crashed (`KeyError: 'file'`): the import record stores the file under `stored`. | read `stored`; `lbe import` prints it |
| music.json from analysis failed schema validation: source type `analysis` is not a schema value. | type taken from the import (`audio` / `midi`) |
| A chord before the first detected beat got bar 0 (schema: ≥ 1). | beat 0 moved back by whole bars to the first chord; bar lines documented as assuming the first beat is a downbeat |
| Beat-synchronous segments ended after the excerpt (validation error). | segments cut at the excerpt end; the report shows the cut times |
| `lbe audio` etc. without music.json ended in a Python traceback. | friendly message naming the step that creates the file |
| An empty quiz (fresh `creative.json`) was reported as "duplicate answer options". | "N answer option(s) empty – fill in creative.json (phase 6)" |
| **Workflow gap:** an analysed excerpt (e.g. 13.3 s) stayed 13.3 s long – the 61–70 s episode could not be produced from a real song. | new `lbe arrange` (runs inside `lbe analyze`): excerpt repeated a whole number of times into a seamless loop closest to 66 s; chords and evidence unchanged; refuses with fitting excerpt lengths when nothing fits; 4 unit tests |

**Result after the fixes**

| Step | Status | Measured |
|---|---|---|
| new / import (read-only copy, SHA-256, 44.1 kHz excerpt) | PASS | |
| analyze (cached pipeline + verification + report) | PASS | 6–11 s for a 13.3 s excerpt; 0 validation errors; STOP for approval printed |
| arrange | PASS | 13.333 s × 5 = 66.665 s loop, 20 chord events, 62 note events |
| build / audio | PASS | audio QA overall PASS (loop seam PASS, phone speaker PASS) |
| storyboard with the untouched creative.json | PASS (refused correctly) | "3 answer option(s) empty" |
| render without analysis approval | PASS (refused correctly) | "⏸ analysis not approved" |
| approve + render of the smoke episode | NOT TESTED | approvals are only given by the owner; the gates are unit-tested |

**Analysis accuracy on this excerpt** (true: Cmaj7 · Am7 · Dm9 · G7sus4 → G7, 72 BPM, C major,
no drums):

| | Result | Confidence shown |
|---|---|---|
| Key | G major (26.7 s excerpt: F major) – wrong; Essentia said C major | low |
| Tempo | 99.38 BPM – wrong (no drums) | warning "can be off ×2/×0.5" |
| Cmaj7 | Cmaj7 ✓ | low · needs_review |
| Am7 | Am9 (root ✓) | low · needs_review |
| Dm9 | Dm9 ✓ | medium · needs_review |
| G7sus4 → G7 | one Gmaj7 segment (root ✓, quality ✗; G7 and G7sus4 listed as alternatives) | low · needs_review |

In the longer 26.7 s run, C/E came out as **Em at medium confidence** and Fm6 + B♭9 merged into
one segment (flagged `conflict`). Conclusion: the verification flags most errors, but "medium"
can still be wrong, and without drums tempo and segment boundaries are unreliable. The analysis
approval stop is essential; every chord must be checked by the owner (or corrected) before
production.

## 7. Environment setup script
__SETUP__
