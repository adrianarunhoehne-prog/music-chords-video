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
| Internal test episode, final 1080×1920@60 – render + QA | __FINAL_STATUS__ | __FINAL_COUNTS__ |
| Delivery package (`lbe package`) | __PACKAGE_STATUS__ | `exports/test-backdoor-loop/` |
| Visual review by Claude (contact sheets + frame strips) | PASS after fixes | 4 visual defects found and fixed, see § 4 |
| Analysis benchmark (synthetic audio) | __BENCH_STATUS__ | see § 5 |
| Real-episode workflow smoke test (new → import → analyze → approval gates) | __SMOKE_STATUS__ | see § 6 |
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
| preview 540×960@30 | 2000 | __PREVIEW_SEC__ s | __PREVIEW_MUX__ s |
| final 1080×1920@60 | 4000 | __FINAL_SEC__ s | __FINAL_MUX__ s |

### QA on the delivered MP4 (final)
__FINAL_TABLE__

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
__SMOKE__

## 7. Environment setup script
__SETUP__
