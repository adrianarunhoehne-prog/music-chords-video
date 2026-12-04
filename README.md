# letsbreakdown.adrian – Music Visualization & Entertainment Engine

Production engine for faceless, English-language music shorts (61–70 s, 9:16) built around the
**Horizontal Voice Leading Visualization**: time runs horizontally, every voice is a glowing
line in its own colour, the sounding notes are bright labelled dots at a fixed playhead.

Main format: **Guess the Song** – chords and bass only (no melody), 2–4 answers, reveal at
10–15 s, breakdown, seamless loop.

```
song section ─▶ import ─▶ analysis + verification ─▶ ⏸ owner approval ─▶ voicings + MIDI
   ─▶ audio reconstruction ─▶ storyboard ─▶ full preview ─▶ ⏸ owner approval ─▶ final 1080×1920
   ─▶ QA on the real MP4 ─▶ delivery package
```

## Quick start
```bash
bash scripts/setup.sh                 # ffmpeg, FluidSynth, Python venv (locked), Node packages
source .venv/bin/activate
lbe test-episode --final              # internal test: synthetic progression → preview + final + QA
lbe package test-backdoor-loop        # → exports/test-backdoor-loop/
python -m pytest && npm test          # unit tests
```

## Documentation
| File | Content |
|---|---|
| `CLAUDE.md` | rules and workflow for every Claude Code session |
| `PROJECT_SPEC.md` | the owner's master instruction (verbatim, German) |
| `docs/ARCHITECTURE.md` | components, data flow, file formats, timing contract |
| `docs/TECH_EVALUATION.md` | evaluated tools, install results, licences, limits |
| `docs/TEST_RESULTS.md` | every test with PASS / WARNING / FAIL / NOT TESTED |
| `docs/REFERENCE_ANALYSIS.md` | reference-video analysis (waiting for the video) |
| `docs/DECISIONS.md` | binding decisions and deviations (project memory) |
| `.claude/skills/*/SKILL.md` | task skills for Claude Code |

Free tools only (Remotion is free for individuals and companies of up to 3 people). Source
audio never enters git; videos use re-synthesised audio.
