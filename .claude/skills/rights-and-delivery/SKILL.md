---
name: rights-and-delivery
description: Document rights (audio origin, used material, images, licence status, risks, open questions) and build the final delivery folder with master video, preview, audio, MIDI, cover, thumbnail, captions, hashtags, docs and sources. Use in phase 12 or when the owner asks about publishing risks.
---
# Rights review + social packaging (rights-review, social-media-packaging)

- Rights fields live in `episodes/<id>/episode.json → rights` (audioSource, musicalMaterial,
  images, risk, open questions). Fill them truthfully; this is documentation, never legal
  clearance (§27). Re-synthesised chords of a real song can still be protected material.
- Source audio never leaves `episodes/<id>/source|work` (git-ignored); the package contains
  only our own re-synthesised audio.
- `lbe package <id>` (needs final render + final QA without FAIL; real episodes need preview
  approval) → `exports/<id>/`: `video/` master (one 9:16 file serves TikTok/Reels/Shorts) +
  preview, `audio/` WAV, MIDI, preset, meta, `visual/` cover + thumbnail from the hook (no
  spoiler), palette, logos, `social/captions.md` (TikTok caption, hashtags, titles, Reels caption,
  Shorts title/description – drafts from creative.json `social`), `docs/` chord table, storyboard,
  QA reports, render info, RIGHTS.md, SOURCES.md, contact sheets, `source/` reproducible inputs.
- Captions: English, no invented statistics, no scoring, no spoiler of the answer.
