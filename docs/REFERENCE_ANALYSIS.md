# Reference Analysis Report (§4)

**Status: PENDING – the reference video has not been provided yet.**

The visual engine was built from the written brief (§4–§6, §32). As soon as the reference video
is in `input/references/`, this report is filled in and the visual engine is compared with it.
Only the *musical motion logic* of the reference is adopted; its branding, logo, exact design
and other individual creative elements are not copied (§4).

## How the analysis runs
```
lbe reference input/references/<video>.mp4          # → docs/reference/<video>/
```
Produces (`engine/lbe/reference.py`):
* container facts (size, fps, codec, duration);
* a frame every 0.5 s and contact sheets (24 frames each) for frame-by-frame review;
* scene cuts (ffmpeg scene score);
* dominant motion of moving content (block matching with sub-pixel refinement, static overlays
  ignored) → direction and speed in px/s, e.g. "content moves right→left at 150 px/s";
* colour statistics (share of near-black pixels, mean luma, dominant hues).

Tool validation (2026-12-04, synthetic clip with content scrolling right→left at a known
75 px/s): measured −80 px/s, direction "content moves right→left" – correct direction, speed
within 7 %. Phase correlation and median-subtraction methods were tried first and failed
("static") because the static playhead and labels dominate; block matching replaced them.

## Report structure (filled in after the video arrives)
For every point: what the reference does (with frame times), what our engine does now, and
whether we adopt, adapt or deliberately differ.

| # | Aspect (§4) | Reference (frames) | Our engine today | Decision |
|---|---|---|---|---|
| 1 | Single frames – overall composition | – | black stage, chord label top, stage centre, caption below, watermark above the platform UI band | – |
| 2 | Direction of motion | – | time scrolls right→left past a fixed playhead (150 px/s at 1080 px) | – |
| 3 | Position of the note lines | – | linear semitone axis, axis break between bass and upper voices, octave grid | – |
| 4 | Behaviour of individual voices | – | one continuous line per voice, constant colour, common tones tied | – |
| 5 | Chord changes | – | label switches on the first frame at/after the chord start, 0.1 s ghost of the old label; chord ticks on the timeline | – |
| 6 | Position of the glowing note dots | – | dots sit on the playhead (40 % of the safe width) | – |
| 7 | Current pitch display | – | note labels with octave (e.g. B♭4) next to the dots, collision-free | – |
| 8 | Animation timing | – | glide 90 ms (≤ 45 % of the note) starting at the onset; onset flash decays | – |
| 9 | Transitions between chords | – | easeOutCubic glide, identical for line and dot; movement labels (+2 / −1) in analysis scenes | – |
| 10 | Typography | – | Inter (labels, text), IBM Plex Mono (meta), Noto Music (♭ ♯) | – |
| 11 | Information hierarchy | – | chord name > notes > explanation > meta | – |
| 12 | Composition and spacing | – | master safe zone for TikTok / Reels / Shorts (`config/platforms`) | – |
| 13 | Relation between music and motion | – | every visual event is on the first frame at/after its audio event; QA measures it on the MP4 | – |

## Measurements
_(inserted from `docs/reference/<video>/reference-measurements.json`)_

## Differences adopted into the engine
_(list, each with the commit and the before/after contact sheet)_
