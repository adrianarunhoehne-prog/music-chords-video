---
name: creative-quiz-storyboard
description: Write English hooks, quiz questions, 2–4 answer options, difficulty, retention structure and plain-English musical explanations, then build and validate the timed storyboard. Use in phases 6–7 or when changing an episode's creative flow.
---
# Creative + quiz + storyboard (content-format, quiz-generator, difficulty, retention, explainer, storyboard)

- Creative input: `episodes/<id>/creative.json` – hook, question, difficulty, options (exactly
  one `correct`), answerReveal, highlight, optional `social` block for captions.
- Rules enforced by `engine/lbe/quiz/validate_quiz`: 2–4 options, one correct, no duplicates,
  reveal 10–15 s, no melody voices, no scoring/points/"tap"/"only 3% can…" phrasing.
  Wrong answers must be plausible (same era/genre/feel) – human check, listed as NOT TESTED in QA.
- Difficulty is editorial (easy/medium/hard), never a fake statistic.
- `answerMode: "comments"` (owner's choice per episode): no options, no countdown, no reveal; the
  song name must not appear anywhere on screen; the question invites guesses in the comments.
- `lbe storyboard <id>` → `storyboard.json` (machine-readable scenes snapped to chord starts,
  overlays, camera, captions, quiz timing) + `storyboard.md` (readable timeline).
  Retention template (`config/formats/guess-the-song.json`): hook 0–3.3 s, quiz, countdown,
  reveal in the 10–15 s window, breakdown, voice-leading focus, highlight, loop back to the hook.
- Explanations: `engine/lbe/storyboard/explainer.py` (chord captions, special moves such as
  backdoor, minor iv, sus resolution). Keep them short, accurate, no jargon without meaning.
- Arranged loops with layers (e.g. a build-up pass by pass): creative.json `sceneStarts` ({scene type: section id
  or seconds}) puts scene changes on the section starts, `layerTitles` ({section id: English text}, `layerTitleSec`)
  shows a short large title where a layer comes in; a scene title overlapping it starts after it.
