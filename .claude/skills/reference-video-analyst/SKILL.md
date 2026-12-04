---
name: reference-video-analyst
description: Analyse the owner's reference video frame by frame (motion direction and speed, scene cuts, colour, typography, layout, chord-change behaviour) and write docs/REFERENCE_ANALYSIS.md. Use when a reference video is uploaded or the visual motion logic must be compared with the reference.
---
# Reference video analyst (§4)

1. The owner uploads the video to `input/references/` (GitHub web upload works from Safari).
   It is git-ignored by default; never publish it.
2. `lbe reference input/references/<file>` → `docs/reference/<name>/`: ffprobe facts, frames
   every 0.5 s, contact sheets, scene cuts, colour statistics and the dominant motion of moving
   content (block matching + sub-pixel fit). Validated on our own test video: measured
   80 px/s right→left vs. 75 px/s true.
3. Look at every contact sheet yourself (Read the PNGs). For the moments around chord changes,
   extract denser frames: `ffmpeg -ss T -t 1 -i file -vf fps=30 out_%03d.png`.
4. Write `docs/REFERENCE_ANALYSIS.md` with the checklist from PROJECT_SPEC §4: frames, motion
   direction, line positions, voice behaviour, chord-change display, dot positions, current-pitch
   display, animation timing, transitions, typography, hierarchy, spacing, music↔motion relation.
5. Adopt the motion logic only. Do not copy branding, logo or exact design; list what we take
   and what we deliberately do differently.
