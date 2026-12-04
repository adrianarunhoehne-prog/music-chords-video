# Architecture

Two runtimes, one data contract:

* **Python engine** (`engine/lbe`, CLI `lbe`) – everything musical: analysis, verification,
  theory, voice leading, audio, storyboard, QA, packaging. Python because the audio/MIR
  ecosystem (librosa, Essentia, Basic Pitch, mir_eval, pyloudnorm) lives there.
* **Visual engine** (`visual/`, Remotion 4 + React/TypeScript) – renders frames from a JSON
  manifest. It contains no song data and no music theory; it only draws what the manifest says.

The PROJECT_SPEC §23 example layout (`analysis/`, `audio-engine/`, `music-engine/`, …) is
mapped onto these two packages instead of separate top-level folders, so each concern has one
home and imports stay simple.

## Data flow

```
input file ──lbe import──▶ episodes/<id>/source (read-only, sha256) + work/analysis.wav
            ──lbe analyze─▶ work/analysis/ (cache)  →  analysis/verification.json
                            → analysis/ANALYSIS_REPORT.md + music.json (draft, statuses)
            ──lbe arrange─▶ excerpt × k = 61–70 s seamless loop (analysis/music.excerpt.json kept);
                            runs inside analyze; chords and evidence unchanged
            ⏸ approve-analysis (stores music.json sha256)
progression.json (authored tests) ─lbe build─▶ music.json
music.json ──lbe build──▶ validation + build/reconstruction.mid
           ──lbe audio──▶ build/audio/reconstruction.wav + stems + audio-meta.json (audio QA)
music.json + creative.json ──lbe storyboard──▶ storyboard.json/.md (quiz validated)
music + storyboard + episode + config ──manifest──▶ build/manifest.<preset>.json
           ──lbe render──▶ Remotion (silent) ─ffmpeg mux (WAV→AAC)─▶ exports/<id>_<preset>.mp4
           ──lbe qa─────▶ qa/<preset>/qa-report.md|json + contact sheets
           ⏸ approve-preview (stores preview sha256)   →  final  →  lbe package → exports/<id>/
```

## The music data source (`schemas/music-data.schema.json`, v1.0.0)
One JSON per episode (`music.json`), JSON Schema 2020-12 plus semantic validation
(`lbe.data.semantic_errors`): no overlapping chords, symbol ↔ pitch classes ↔ bass, voicing
contains the required tones, lowest note = bass, one note per voice at a time, note names match
MIDI numbers. Every chord and note carries `classification`, `confidence`
(`level`, `basis`, `calibrated: false`) and `verification.status`. `revision` + `history` version
the content; `schemaVersion` + `lbe.data.migrate` version the format.

## Timing contract (§21)
* Master clock = audio samples. A note at time t starts at sample `round(t·sr)`.
* Frame f shows `t = f/fps + 0.1 ms` (tolerance for 6-decimal storage). An event becomes
  visible on the first frame with t ≥ start: never early, at most one frame late.
* Video is rendered silent; the QA'd WAV is muxed afterwards, so the delivered audio is the
  approved reconstruction (QA verifies offset 0 ms and correlation ≈ 1 against the WAV).
* QA measures the chord-label switch frame for every chord change (21/21 exact in the test).

## Visual model
* Stage: time scrolls right→left past a playhead at 40 % of the safe width (150 px/s at 1080 px).
* Pitch map: linear semitones, the empty range between bass and upper voices compressed with an
  axis break; octave grid lines.
* A voice is one continuous line; a pitch change is an easeOutCubic glide that starts at the
  onset and is exactly the path of the active dot (cubic Bézier with control points at 1/3 and
  2/3), so nothing moves before the sound. Common tones are tied (no flash, no new node).
* Scene layouts (hook, quiz, breakdown, focus) morph over 0.6 s. Overlays leave in 0.25 s and
  arrive in 0.4 s; when the layout morphs, arriving overlays wait 0.3 s (out → move → in), and a
  caption waits until the quiz options are gone, so two text blocks never overlap.
* Loop: notes and chords are mirrored ± one loop length, so the first frame continues the last.

## Audio model
Deterministic numpy synths (warm pad, glass keys, sub bass with phone "presence" layer) +
FluidSynth strings (FluidR3_GM) → synthetic-IR reverb → wrap of the tail for loops → circular
mastering (HPF, glue compressor, gain to −14 LUFS, true-peak limiter −1 dBTP).

## Caching and incremental work (§31)
* Analysis steps cached by audio hash + step version.
* `lbe render --remux` re-muxes new audio onto an existing video when music.json is unchanged.
* Render manifests, render info (hashes, timings) and QA reports are files, so an interrupted
  session can continue from `lbe status`.

## Formats
`config/formats/guess-the-song.json` is the implemented template (format A). Formats B–F
(§14) need their own storyboard templates; the data model, renderer and quiz validator are
format-independent.
