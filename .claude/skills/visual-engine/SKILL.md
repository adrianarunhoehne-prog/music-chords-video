---
name: visual-engine
description: Work on the Remotion visual layer – Horizontal Voice Leading stage, glowing note dots, labels, overlays, brand identity, motion, audio sync and the seamless loop. Use when changing the look, layouts, animation timing, logos or when frames show visual bugs.
---
# Visual engine (brand-identity, HVL visualizer, motion-graphics, audio-sync, seamless-loop)

- Code: `visual/src/` (TypeScript, Remotion 4). Layout authored at 1080×1920, scaled.
  - `engine/time.ts` timing contract (first frame with t ≥ start, TIME_EPS 0.1 ms),
    `engine/pitch.ts` pitch→y (compressed gap between bass and upper voices), `engine/labels.ts`
    label collision, `engine/layout.ts` layouts per scene (hook/quiz/breakdown/focus) with
    0.6 s morphs.
  - `components/HorizontalVoiceLeading.tsx` stage (time runs right→left past a playhead at
    40 % width), `VoiceLine.tsx` (glides start AT the onset and are the exact path of the dot),
    `ActiveNote.tsx` (dot, halo, onset flash), `Overlays.tsx`, `Brand.tsx`, `AtmosphereLayer.tsx`.
- Brand: `config/brand/brand.json`, palettes `config/palettes/moods.json`, logo exports
  `node visual/render.mjs logo <primary|profile|mono|transparent|small> out.png` → `assets/logos/`.
- Safe zones: `config/platforms/safe-zones.json` (master: top 230, bottom 400, left 64,
  right 140); `visual/tests/layout.test.ts` checks every layout.
- Check visually: `lbe stills <id> --frames 0,700,2400` then Read the PNGs; for motion, extract
  consecutive frames around a chord change (see render-qa).
- Loop: notes and chords are mirrored ± one loop length, so frame 0 continues the last frame.
- Scene changes (`compositions/EpisodeVideo.tsx`): overlays leave in 0.25 s, arrive in 0.4 s;
  during a layout morph arriving overlays wait 0.3 s (out → move → in); captions wait until the
  quiz options are gone. Every overlay must fade – nothing may pop in or out in one frame. Check
  scene changes with a frame strip, not only with stills.
- Tests: `npm test` (vitest) and `npm run typecheck`.
