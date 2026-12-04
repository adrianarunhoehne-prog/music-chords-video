---
name: environment-inspector
description: Check OS, hardware, installed tools, Python/Node dependencies, render capability and network limits for the letsbreakdown.adrian engine, set up a fresh machine, or evaluate cloud rendering. Use when a session starts on a new machine, a tool is missing, or rendering capacity/cost questions come up.
---
# Environment inspector (environment-inspector + cloud-rendering)

- `lbe env` – versions of ffmpeg, FluidSynth + soundfont, Node, Remotion, Chromium path,
  Python packages. `bash scripts/setup.sh` installs everything (idempotent, free tools only).
- Hardware check: `nproc`, `free -h`, `nvidia-smi` (no GPU needed; Remotion renders on CPU).
- Measured on the cloud container (4 vCPU, no GPU): preview 540×960@30 ≈ 50 s, final
  1080×1920@60 ≈ 265 s for 66.7 s of video (`docs/TEST_RESULTS.md`).
- Known network blocks in the default cloud environment: download.pytorch.org,
  dl.fbaipublicfiles.com (Demucs weights), huggingface, GitHub release assets. Demucs therefore
  cannot run here; HPSS is used. The owner can allow those hosts in the environment settings.
- Cloud rendering: `.github/workflows/render-test.yml` (manual dispatch) runs the internal test
  on a GitHub-hosted runner (free minutes on the owner's plan). Status: NOT TESTED until run.
  Remotion Lambda / paid render farms need explicit owner approval (cost).
- Chromium: `config/rendering/presets.json → browserExecutable`; if missing, Remotion downloads
  its own headless shell (needs network).
