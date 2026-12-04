---
name: render-qa
description: Render previews and finals, run automated QA on the actual MP4 (container, sync, audio, black/frozen frames, loop seam, safe zones, musical/quiz checks), extract frames and contact sheets, and inspect motion. Use in phases 8, 10 and 11 and whenever a render must be verified.
---
# Render + frame inspection + QA (render-engine, frame-inspector, quality-assurance)

- `lbe render <id> --preset preview|final|final30 [--frames a-b] [--remux]` – Remotion renders
  silent video (`visual/render.mjs`, BT.709 / yuv420p), ffmpeg muxes the approved WAV (AAC,
  faststart). Approval gates are enforced. Logs in `logs/`, timing in `build/render-info.*.json`.
- `lbe qa <id> --preset …` → `episodes/<id>/qa/<preset>/qa-report.md|json` + contact sheets
  (frames at chord changes, scene starts, every 5 s, last frame). Checks: resolution, fps, frame
  count, codec, colour tags, aspect, duration vs audio, 61–70 s window, faststart, full decode,
  music.json validation and match, quiz rules, MP4 audio offset vs WAV, loudness/true peak after
  AAC, chord-label switch frame per chord change, onset flash, worst-case A/V offset, empty and
  frozen frames, loop seam, safe-zone bands, WAV QA. Human review items stay NOT TESTED.
- The label-switch check reads only the region where the active layout draws the chord label
  (`SMALL_LABEL_LAYOUTS` in `engine/lbe/qa/__init__.py` must match `layout.ts`); changes where a
  morph moves the label are reported as not measurable – verify those by hand on frames
  expected−1 / expected.
- Always look at the contact sheets yourself, and check motion: extract consecutive frames
  around a transition (`ffmpeg -ss T -t 0.3 -i mp4 -vf fps=60 f_%03d.png`) and view them as a
  strip. Stills alone do not prove smooth motion.
- Never report a render or test as done/passed unless you ran it and read the result.
