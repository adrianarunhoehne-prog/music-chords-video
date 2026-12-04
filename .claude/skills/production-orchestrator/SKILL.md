---
name: production-orchestrator
description: Run and track an episode through the 12-phase letsbreakdown.adrian workflow (briefing, import, analysis, approvals, creative, storyboard, preview, final, QA, delivery). Use at the start of any episode work, when resuming a session, or when the owner asks where an episode stands. Covers project memory (decisions log) and format choice.
---
# Production orchestrator (§25, project-orchestrator + project-memory + content-format-director)

1. `lbe status <id>` – phase, approvals, whether music.json changed since approval, QA results.
2. Follow the phase order in `CLAUDE.md`. In phase 1 ask the owner for song, artist and a
   section whose length repeats into 61–70 s (whole bars); `lbe analyze` checks and arranges it.
   Two hard stops:
   - Phase 5: send `analysis/ANALYSIS_REPORT.md` (+ reconstruction WAV/MP4 and stills via
     SendUserFile). Wait for an explicit "freigegeben"/approval. Then
     `lbe approve-analysis <id> --by "<owner>"`.
   - Phase 9: send the full preview MP4 with a short German list of known weaknesses. Wait.
     Then `lbe approve-preview <id> --by "<owner>"`.
   Never approve on the owner's behalf; corrections → rebuild → new approval.
3. Formats: the owner chooses. Implemented storyboard template: `guess-the-song`
   (`config/formats/guess-the-song.json`). Other formats (B–F) are specified in PROJECT_SPEC §14
   but have no template yet – say so and build the template before promising that format.
4. Project memory: record binding decisions, design changes and lessons in `docs/DECISIONS.md`
   (date, decision, reason). Episode history lives in `episodes/<id>/episode.json` (status) and git.
5. Resuming after a context reset: read `CLAUDE.md`, `docs/DECISIONS.md`, `lbe status <id>`.
