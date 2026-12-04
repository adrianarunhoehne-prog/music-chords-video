# letsbreakdown.adrian – production engine

Faceless, English-language music shorts (61–70 s, target 66 s), built around the **Horizontal
Voice Leading Visualization**. Full owner brief (German, verbatim): `PROJECT_SPEC.md` (§ numbers
below refer to it). Decisions and deviations: `docs/DECISIONS.md`.

## Talk to the owner
- Communicate in **German**; everything public (video text, captions, titles) in **English**.
- The owner works from an iPhone and does not code: deliver files they can open (SendUserFile,
  rendered MP4/PNG), give short German status lines, no code walls.
- Never suggest songs and never pick a publication song unless asked (§7, §29).

## Fixed creative rules (§32 – do not change on your own)
Black #000 OLED background · time runs horizontally, pitch vertically · **no falling notes** ·
one consistent colour per voice · glowing note dots with labels (e.g. B♭4) · Guess the Song
is the main format · **no melody** in Guess-the-Song audio · **no score/points/fake taps** ·
musically flowing reveal (no impact sound, no confetti) · seamless loop · original analysis
outside labelled "What if" experiments · minimal running costs.

## Hard rules
- **Two approval stops** (§25): phase 5 analysis approval and phase 9 full-preview approval.
  `lbe approve-analysis|approve-preview --by <name>` only after the owner approved explicitly in
  the conversation. Rendering refuses unapproved or changed data (music.json hash).
- **Never invent notes or chords** to continue production. Unconfirmed = `unverified_hypothesis`
  / `needs_review`, shown as such, production pauses (§10).
- Classifications: detected_chord, transcribed_notes, reconstructed_voicing,
  simplified_arrangement, unverified_hypothesis (+ authored_test_data, reimagined_harmony,
  didactic_reconstruction). Confidence levels are rule-based agreement levels, **not calibrated
  probabilities** (`calibrated: false`).
- **Never claim a render/test ran or passed without verifying it.** QA statuses PASS / WARNING /
  FAIL / NOT TESTED; PASS only if actually executed (§26.7).
- **Copyright** (§27): source audio stays local (`.gitignore` excludes all audio, `input/`,
  `episodes/*/source|work|build|exports`). The video uses re-synthesised audio only. No fake legal
  clearance. Never circumvent protection to obtain music.
- No paid APIs, services, plugins or subscriptions without explicit approval.
- Inspect files before changing them; verify origin/licence of new packages (docs/TECH_EVALUATION.md).

## Workflow (one episode = `episodes/<id>/`)
```
lbe new <id> --artist A --title T --section "chorus"     # phase 1 (owner gives song + section)
#   section length must repeat into 61–70 s (e.g. 4 bars at 72 BPM = 13.3 s × 5); analyze says if not
lbe import <id> <file> --start S --end E                 # phase 2 (read-only copy + sha256)
lbe analyze <id>                                         # phases 3–4 -> analysis/ANALYSIS_REPORT.md;
                                                         # excerpt auto-repeated to a 61–70 s loop
                                                         # (lbe arrange <id> [--repeats N] to redo;
                                                         #  --bars 18-33,18-33,34-37 plays bar ranges)
#   real mixes: record an external chord reference (owner screenshots of a chart/app) in
#   analysis/crosscheck.json, then `lbe crosscheck <id>` scores it bar by bar against the audio
#   -> analysis/CROSSCHECK.md + music.json (conflicts stay conflicts; the owner decides).
#   A Hooktheory clipboard export (human TheoryTab) is decoded by lbe.verification.hooktheory
#   and added under "references" (placed from an excerpt bar, takes precedence where it covers).
#   Tutorial screenshots: chords as a manual reference file (`repeats` for a cycle; basis written).
#   `lbe chordchart <id>` draws the owner's chord chart (PNG) of music.json.
#   `lbe compare <id>` = INTERNAL review MP4s (original + reconstruction together, chord on
#   screen) in build/review/ – they contain original audio: send only to the owner, never export.
  ⏸ owner reviews report + `lbe audio` reconstruction + stills -> explicit approval
lbe approve-analysis <id> --by <owner name>              # phase 5
edit creative.json (hook, question, 2–4 options, reveal)  # phase 6
#   or answerMode "comments": no options, no reveal, viewers guess in the comments
lbe build <id> && lbe audio <id> && lbe storyboard <id>  # phase 7
#   sound: preset in episode.json soundPreset (config/audio/instruments.json); `lbe soundcompare <id>`
#   measures it against the original section -> SOUND_COMPARE.md (guide values, the original has vocals)
lbe render <id> --preset preview && lbe qa <id> --preset preview   # phase 8 (full length)
  ⏸ send preview MP4 + weaknesses -> explicit approval
lbe approve-preview <id> --by <owner name>               # phase 9
lbe render <id> --preset final && lbe qa <id> --preset final       # phases 10–11
lbe package <id>                                         # phase 12 -> exports/<id>/
```
`lbe status <id>` shows where an episode stands; `lbe test-episode [--final]` runs the full
internal test on synthetic data; `lbe render --remux` re-muxes new audio without re-rendering
video (only if music.json is unchanged).

## Where things are
- `engine/lbe/` Python: `theory` (spelling, chords, keys, functions) · `data` (schema + semantic
  validation, versioning) · `voiceleading` (Viterbi voicings, Hungarian voice IDs) ·
  `arrangement` (segments → music.json) · `analysis` (ingest, chords, bass, key, Basic Pitch,
  cached pipeline, benchmark) · `verification` · `audio` (synths, FluidSynth, mastering, audio QA) ·
  `storyboard` · `quiz` · `render` (manifest, Remotion + ffmpeg mux, approvals) · `qa` (QA on the
  actual MP4) · `reference` (reference-video measurements) · `cli`.
- `visual/` Remotion 4 (TypeScript): `src/engine` (time, pitch map, labels, layouts),
  `src/components`, `src/compositions`; `render.mjs` is the render entry point.
- `schemas/music-data.schema.json` – the single machine-readable music source format.
- `config/` brand, palettes, platforms (safe zones), rendering presets, audio presets, formats.
- `.claude/skills/` task skills; `docs/` architecture, tech evaluation, tests, reference analysis.

## Timing contract (§21)
Audio sample = round(t·sr); frame f shows t = f/fps (+0.1 ms tolerance for 6-decimal storage);
an event appears on the first frame with t ≥ start (≤ 1 frame late, never early). Video is
rendered silent and muxed with the QA'd WAV; QA measures label switch frames and MP4 audio offset.

## Environment
`bash scripts/setup.sh` (apt ffmpeg/fluidsynth/FluidR3_GM, uv venv from `requirements.lock`,
basic-pitch `--no-deps`, `npm ci`). Activate with `source .venv/bin/activate`. Tests:
`python -m pytest` and `npm test`. Typecheck: `npm run typecheck`.
