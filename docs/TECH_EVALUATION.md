# Technology evaluation (§3, §8, §22)

Environment of the first build session: Linux cloud container (Ubuntu 24.04), 4 vCPU, 15 GB
RAM, no GPU. Network policy allows PyPI, npm and Ubuntu apt; it blocks download.pytorch.org,
dl.fbaipublicfiles.com, huggingface.co, GitHub release assets and Google storage (Chrome for
Testing). All versions are pinned (`requirements.lock`, `package-lock.json`).

## Chosen stack

| Area | Tool (version) | Licence | Why / result |
|---|---|---|---|
| Rendering | Remotion 4.0.548 + React 19 | Remotion licence: free for individuals and companies ≤ 3 people | Frame-exact React rendering, deterministic, CPU only. Rendered with the preinstalled Chromium headless shell. **Works** (preview + final rendered and QA'd). |
| Video I/O | ffmpeg 6.1.1 (Ubuntu) | LGPL/GPL build | Mux, probe, frame extraction, decode checks. |
| Fonts | Inter, IBM Plex Mono, Noto Music (@fontsource 5.3.0) | OFL-1.1 | Noto Music supplies ♭ ♯ 𝄪 𝄫 (Inter has none). |
| Audio synths | own numpy synths | project code | Deterministic, no plugins, no cost. |
| Sampled strings | FluidSynth 2.3.4 + FluidR3_GM | LGPL-2.1 / MIT | Free GM soundfont, CLI rendering. |
| Loudness | pyloudnorm 0.2.0 | MIT | ITU-R BS.1770 integrated loudness. |
| Beat/tempo, chroma | librosa 1.0.1 | ISC | Beat tracking, CQT chroma, pYIN, HPSS. |
| Key/chords (2nd opinion) | Essentia 2.1b6.dev1389 | **AGPL-3.0** | Used as an independent second opinion only; fine for private use and for publishing videos. If the engine code itself is ever distributed, the AGPL applies. |
| Note transcription | Basic Pitch 0.4.0 (ONNX model via onnxruntime 1.32.0) | Apache-2.0 / MIT | Installed with `--no-deps` because its TensorFlow pin has no Python 3.13 wheels; the bundled ONNX model runs on onnxruntime. Works; accuracy on pads is low (note F1 ≈ 0.2). |
| Evaluation | mir_eval 0.8.2 | MIT | Standard chord/transcription metrics for the benchmark. |
| MIDI | pretty_midi 0.2.11, mido 1.3.3 | MIT | MIDI export. |
| Theory cross-check | music21 10.5.2 | BSD-3 | Available; own theory module is used in the pipeline. |
| Validation | jsonschema 4.26.0 | MIT | Music data schema. |
| Images | Pillow 13.0.0 | MIT-CMU | Contact sheets. |
| Tests | pytest, vitest 3.2.4, TypeScript 5.9.3 | MIT | 55 Python + 11 TypeScript tests. |

## Evaluated, not used (yet)

| Tool | Status | Reason |
|---|---|---|
| Demucs (stem separation) | **blocked here** | Model weights are downloaded from dl.fbaipublicfiles.com / download.pytorch.org, both blocked by the environment's network policy. HPSS (librosa) is used instead. The owner can allow these hosts in the environment settings, or run Demucs in the GitHub Actions workflow. |
| TensorFlow Basic Pitch backend | not installable | no cp313 wheels; ONNX backend used. |
| Remotion Lambda / cloud render farms | not used | running costs; needs explicit approval. |
| Paid chord APIs / plugins | not used | §1/§31: no paid services without approval. |
| GPU rendering | not needed | 66.7 s final renders in 4.5–5 min on 4 vCPU. |

## Render performance (measured over several runs, test episode, 66.7 s)

| Preset | Size | fps | Frames | Video render | Mux |
|---|---|---|---|---|---|
| preview | 540×960 | 30 | 2000 | 50–54 s | ≈ 2 s |
| final | 1080×1920 | 60 | 4000 | 262–283 s | ≈ 2 s |

60 fps doubles the frames and the 4× pixel count makes each frame ≈ 2.7× slower (x264
`slow`, CRF 16). `final30` (1080×1920@30) is available when render time matters more than
motion smoothness.

## Known limits
* Accuracy numbers come from synthetic audio (our own synth, plus drums) – an upper bound for
  real mixes with vocals. See `docs/TEST_RESULTS.md`.
* Tempo estimation needs percussion; without drums it can fail or double.
* Safe-zone values are a conservative master derived from commonly published platform
  guides; confirm with real upload previews.
