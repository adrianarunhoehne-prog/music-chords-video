"""lbe – letsbreakdown.adrian production engine command line.

Workflow (PROJECT_SPEC §25). Commands marked ⏸ stop for the user:

  lbe env                                  check tools and versions
  lbe new <id> [--format ...]              create an episode folder
  lbe import <id> <file> [--start --end]   copy the user's source file (read-only, hashed)
  lbe analyze <id>                         tempo, key, chords, bass, notes, verification
                                           -> analysis/ANALYSIS_REPORT.md + draft music.json,
                                           excerpt repeated into a 61–70 s loop (lbe arrange)
  lbe arrange <id> [--repeats N]           redo the loop arrangement of the analysed excerpt
  ⏸ analysis approval                      the USER reviews the report; only then:
  lbe approve-analysis <id> --by NAME      records approval + music.json hash
  lbe build <id>                           music.json (authored progression or approved
                                           analysis) -> validation, MIDI
  lbe audio <id> [--preset]                reconstruction WAV + stems + audio QA
  lbe storyboard <id>                      storyboard.json/.md + quiz validation
  lbe render <id> --preset preview         full-length preview MP4 (--remux: new audio only)
  lbe qa <id> --preset preview             QA report on the actual MP4
  ⏸ preview approval                       the USER watches the preview; only then:
  lbe approve-preview <id> --by NAME
  lbe render <id> --preset final           1080x1920 master
  lbe qa <id> --preset final
  lbe package <id>                         exports/<id>/ delivery folder
  lbe status <id>                          where the episode stands
  lbe stills <id> --frames 0,600           quick PNG stills for review
  lbe reference <video>                    reference-video measurements (motion, cuts, colour, frames)
  lbe test-episode                         full internal test with synthetic data
  lbe benchmark                            chord-recognition benchmark (synthetic)
  lbe crosscheck <id>                      score analysis/crosscheck.json (external chords) against the audio
  lbe chordchart <id> [--out PNG]          chord chart of music.json for the owner (phone portrait)
  lbe compare <id> [--label L]             INTERNAL: original + reconstruction together, chord on screen
  lbe soundcompare <id>                    measured sound comparison with the original -> SOUND_COMPARE.md

Approvals are never given by Claude on its own: `approve-*` may only be run after the user
explicitly approved in the conversation, and the name recorded is the user's.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .data import ValidationError, read_json, sha256_file, validate_music, write_json
from .paths import EPISODES_DIR, EXPORTS_DIR, ROOT

TEST_EPISODE = "test-backdoor-loop"


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _ep(eid: str) -> Path:
    p = EPISODES_DIR / eid
    if not p.exists():
        sys.exit(f"episode '{eid}' not found in {EPISODES_DIR.relative_to(ROOT)}/")
    return p


NEXT_STEP = {"music.json": "run `lbe analyze` (song) or `lbe build` (authored test data) first",
             "storyboard.json": "run `lbe storyboard` first",
             "creative.json": "the episode folder is incomplete – recreate it with `lbe new`"}


def _read(ep: Path, name: str) -> dict:
    """Read an episode file, or stop with the step that creates it (no traceback for the owner)."""
    f = ep / name
    if not f.exists():
        sys.exit(f"{f.relative_to(ROOT)} not found – {NEXT_STEP.get(name, 'create it first')}")
    return read_json(f)


def _episode(ep: Path) -> dict:
    return read_json(ep / "episode.json")


def _save_episode(ep: Path, episode: dict) -> None:
    write_json(ep / "episode.json", episode)


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


# --------------------------------------------------------------------------- env

def cmd_env(_a) -> None:
    def ver(cmd: list[str]) -> str:
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return (out.stdout or out.stderr).strip().splitlines()[0]
        except Exception as e:  # noqa: BLE001
            return f"MISSING ({e.__class__.__name__})"

    from .paths import soundfont_path
    rows = {
        "python": sys.version.split()[0],
        "ffmpeg": ver(["ffmpeg", "-version"]),
        "fluidsynth": ver(["fluidsynth", "--version"]),
        "soundfont": str(soundfont_path()) if soundfont_path() else "MISSING",
        "node": ver(["node", "--version"]),
        "remotion": json.loads((ROOT / "node_modules/remotion/package.json").read_text())["version"]
        if (ROOT / "node_modules/remotion/package.json").exists() else "MISSING (npm ci)",
    }
    presets = read_json(ROOT / "config/rendering/presets.json")
    rows["chromium"] = presets["browserExecutable"] if Path(presets["browserExecutable"]).exists() else "not at configured path (Remotion will download its own)"
    from importlib import metadata
    for dist in ("librosa", "essentia", "basic-pitch", "onnxruntime", "mir_eval", "pyloudnorm", "pretty_midi", "music21", "jsonschema", "soundfile"):
        try:
            rows[dist] = metadata.version(dist)
        except metadata.PackageNotFoundError:
            rows[dist] = "MISSING"
    _print(rows)


# --------------------------------------------------------------------------- episode lifecycle

def cmd_new(a) -> None:
    ep = EPISODES_DIR / a.id
    if ep.exists():
        sys.exit(f"{ep} already exists")
    ep.mkdir(parents=True)
    episode = {
        "schemaVersion": "1.0.0", "id": a.id, "internalTest": bool(a.internal_test),
        "artist": a.artist, "title": a.title, "section": {"label": a.section, "start": None, "end": None},
        "format": a.format, "difficulty": a.difficulty, "mood": a.mood, "moodWords": [],
        "soundPreset": a.sound, "instruments": [],
        "status": {"phase": "created", "created": _now(),
                   "analysisApproval": {"approved": False}, "previewApproval": {"approved": False}},
        "rights": {"audioSource": "TBD", "musicalMaterial": "TBD", "images": "none", "risk": "TBD",
                   "note": "fill in before publishing; no automatic legal clearance"},
    }
    _save_episode(ep, episode)
    write_json(ep / "creative.json", {
        "_comment": "English public copy. Fill in after analysis approval. Exactly one correct option.",
        "hook": "Guess the song from its chords.", "question": "Which song is this?", "difficulty": a.difficulty,
        "options": [{"text": "", "correct": True}, {"text": "", "correct": False}, {"text": "", "correct": False}],
        "answerReveal": {"title": "", "subtitle": ""}, "highlight": {"title": "", "chords": []}, "captionsOverride": {}})
    print(f"created {ep.relative_to(ROOT)}/ (episode.json, creative.json)")


def cmd_import(a) -> None:
    from .analysis.ingest import import_source
    ep = _ep(a.id)
    info = import_source(a.file, ep, start=a.start, end=a.end)
    episode = _episode(ep)
    episode["status"]["phase"] = "imported"
    episode["section"].update({"start": a.start, "end": a.end})
    _save_episode(ep, episode)
    _print({k: info[k] for k in info if k in ("stored", "sha256", "probe", "midi", "analysisCopy")})


def snap_to_grid(segments, rows: list[dict], tempo: dict, dur: float):
    """With a confirmed constant-tempo grid, chord boundaries snap to the nearest eighth note
    (the beat-synchronous detector reports them up to ~0.1 s off the grid). Timing only: no
    chord is changed; a segment shorter than an eighth that collapses is dropped from both."""
    if not tempo.get("refined"):
        return segments, rows
    eighth = 30.0 / float(tempo["bpm"])
    phase = float(tempo["beatPhaseSec"])

    def snap(t: float) -> float:
        if t <= 1e-6 or t >= dur - 1e-6:
            return t
        return round(min(max(phase + round((t - phase) / eighth) * eighth, 0.0), dur), 6)

    for s in segments:
        s.start, s.end = snap(s.start), snap(s.end)
    rows = [{**r, "start": snap(r["start"]), "end": snap(r["end"])} for r in rows]
    return ([s for s in segments if s.end - s.start > 1e-6],
            [r for r in rows if r["end"] - r["start"] > 1e-6])


def analysis_music(ep: Path, summary: dict, segments, episode: dict) -> dict:
    """Draft music.json from verified analysis segments. Unverified segments keep their
    classification and status; gaps (no chord / too short) stay gaps – nothing is invented."""
    from .arrangement import build_from_segments
    from .verification import key_consensus
    imp = read_json(ep / "work" / "import.json")
    import soundfile as sf
    dur = sf.info(str(ep / "work" / "analysis.wav")).duration
    # beat-synchronous segments can end a little after the excerpt: cut them at its end
    segments = [s for s in segments if s.start < dur - 1e-6]
    for s in segments:
        s.end = min(s.end, dur)
    kc = key_consensus(summary["key"])
    tempo = summary["tempo"]
    beats = tempo["beatTimes"]
    bpm = float(tempo["bpm"])
    # Beat 0 = first downbeat (refined grid) or first detected beat, moved back by whole bars
    # until it is at or before the first chord, so a pickup chord still lands in bar 1.
    offset = tempo["downbeatSec"] if tempo.get("downbeatSec") is not None else (beats[0] if beats else 0.0)
    first = min((s.start for s in segments), default=0.0)
    while offset > first + 1e-6:
        offset -= 4 * 60.0 / bpm
    meta = {
        "id": episode["id"], "title": episode.get("title") or episode["id"], "kind": "song",
        "key": f"{kc['tonic']} {kc['mode']}", "keySource": "analysis", "keyConfidence": kc["confidence"],
        "bpm": bpm, "beatsPerBar": 4, "offsetSec": round(offset, 6),
        "tempoSource": "analysis",
        "tempoConfidence": {"level": tempo.get("level", "medium"), "basis": tempo["method"] + "; " + tempo["note"],
                            "score": None, "calibrated": False},
        "durationSec": round(dur, 6),
        "sections": [{"id": "s1", "label": episode["section"].get("label") or "excerpt", "start": 0.0,
                      "end": round(dur, 6), "arrangement": "sustain"}],
        "source": {"type": imp.get("type", "audio"), "file": imp["stored"], "sha256": imp["sha256"],
                   "excerpt": imp.get("analysisCopy", {}).get("excerpt")},
        "history": [{"revision": 1, "date": _now(), "author": "lbe.analyze", "change": "draft from automatic analysis"}],
    }
    return build_from_segments(segments, meta=meta, loop=False)


def analysis_report(episode: dict, summary: dict, rows: list[dict], music: dict) -> str:
    from .verification import key_consensus
    kc = key_consensus(summary["key"])
    lines = [f"# Analysis report – {episode.get('artist') or ''} – {episode.get('title') or episode['id']}", "",
             f"Section: {episode['section'].get('label')} ({episode['section'].get('start')}–{episode['section'].get('end')} s)", "",
             "**Status: waiting for analysis approval (PROJECT_SPEC §25 phase 5).** Nothing is rendered before approval.", "",
             "Confidence levels are rule-based agreement levels between independent methods, "
             "not calibrated probabilities.", "",
             f"- Key: **{kc['tonic']} {kc['mode']}** – {kc['confidence']['level']} ({kc['confidence']['basis']})",
             f"- Tempo: **{summary['tempo']['bpm']} BPM** – {summary['tempo']['note']}", "",
             "| # | Start | End | Chord | Classification | Root | Quality | Overall | Status | Evidence |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    dur = music["timebase"]["durationSec"]
    rows = [{**r, "end": min(r["end"], dur)} for r in rows if r["start"] < dur]  # as cut in music.json
    for r in rows:
        if "skipped" in r:
            lines.append(f"| {r['index']} | {r['start']:.2f} | {r['end']:.2f} | – | – | – | – | – | skipped | {r['skipped']} |")
            continue
        cls = "detected_chord" if r["level"] in ("high", "medium") else "unverified_hypothesis"
        ev = "<br>".join(r["evidence"])
        lines.append(f"| {r['index']} | {r['start']:.2f} | {r['end']:.2f} | {r['symbol']} | {cls} | {r['rootLevel']} | "
                     f"{r['qualityLevel']} | {r['level']} | {r['status']} | {ev} |")
    alts = [r for r in rows if "alternatives" in r and r.get("level") != "high"]
    if alts:
        lines += ["", "## Alternatives for segments below high confidence", ""]
        for r in alts:
            lines.append(f"- {r['start']:.2f}–{r['end']:.2f} s **{r['symbol']}**: " +
                         ", ".join(f"{x['symbol']} ({x['score']})" for x in r["alternatives"][:3]))
    lines += ["", "## What the video will contain", "",
              f"- {len(music['chords'])} chord events, {len(music['noteEvents'])} note events "
              "(voicings: transcribed notes where confirmed, otherwise reconstructed by voice-leading optimisation).",
              "- Every reconstructed voicing is labelled `reconstructed_voicing`; it is a plausible arrangement, "
              "not a claim about the record.", "",
              "## To approve", "", "Reply with an explicit approval (or corrections). Claude then runs "
              "`lbe approve-analysis <id> --by <your name>`.", ""]
    return "\n".join(lines)


def cmd_analyze(a) -> None:
    from .analysis import pipeline
    from .verification import verify
    ep = _ep(a.id)
    episode = _episode(ep)
    wav = ep / "work" / "analysis.wav"
    if not wav.exists():
        sys.exit("no work/analysis.wav – run `lbe import` first")
    summary = pipeline.run(wav, ep / "work" / "analysis", sha256_file(wav),
                           use_essentia=not a.no_essentia, use_basic_pitch=not a.no_basic_pitch)
    segments, rows = verify(summary)
    import soundfile as sf
    segments, rows = snap_to_grid(segments, rows, summary["tempo"], sf.info(str(wav)).duration)
    if not segments:
        sys.exit("no chord segments recognised – nothing to approve; check the excerpt")
    music = analysis_music(ep, summary, segments, episode)
    errs = validate_music(music)
    (ep / "analysis").mkdir(exist_ok=True)
    write_json(ep / "analysis" / "verification.json", {"rows": rows, "stats": pipeline.stats(summary), "log": summary["log"]})
    write_json(ep / "music.json", music)
    report = analysis_report(episode, summary, rows, music)
    (ep / "analysis" / "ANALYSIS_REPORT.md").write_text(report)
    episode["status"].update({"phase": "analysis-ready-for-approval", "analysisApproval": {"approved": False},
                              "previewApproval": {"approved": False}})
    _save_episode(ep, episode)
    print(f"analysis written: {ep.relative_to(ROOT)}/analysis/ANALYSIS_REPORT.md")
    print(f"validation errors: {len(errs)}" + ("" if not errs else "\n  " + "\n  ".join(errs[:10])))
    _arrange(ep, repeats=None)
    print("⏸ STOP: the user must review and approve the analysis before anything is rendered.")


def _arrange(ep: Path, *, repeats: int | None) -> bool:
    """Excerpt music.json -> 61–70 s seamless loop (keeps the excerpt in analysis/). The result
    is what the user approves, so the approval covers exactly what is rendered."""
    from .arrangement import arrange_bars, arrange_loop
    excerpt_file = ep / "analysis" / "music.excerpt.json"
    plan = _episode(ep).get("arrangement") if repeats is None else None
    crosschecked = ep / "analysis" / "music.crosschecked.json"
    if crosschecked.exists():
        music = read_json(crosschecked)
    else:
        music = read_json(excerpt_file) if excerpt_file.exists() else _read(ep, "music.json")
    report = ep / "analysis" / "ANALYSIS_REPORT.md"
    try:
        if plan:
            looped = arrange_bars(music, [tuple(r) for r in plan["bars"]], labels=plan.get("labels"), date=_now())
        else:
            looped = arrange_loop(music, repeats=repeats, date=_now())
        errs = validate_music(looped)
        if errs:
            raise ValueError("; ".join(errs[:5]))
    except (ValueError, ValidationError) as e:
        msg = f"Not arranged yet: {e}"
        print(f"arrange: {msg}")
        if report.exists():
            report.write_text(report.read_text() + f"\n## Episode length\n\n{msg}\n")
        return False
    if not crosschecked.exists():
        write_json(excerpt_file, music)
    write_json(ep / "music.json", looped)
    k = len(looped["sections"])
    if plan:
        ranges = ", ".join(f"{f}–{l}" for f, l in plan["bars"])
        line = (f"Bars {ranges} of the analysed excerpt are played in this order as a "
                f"{looped['timebase']['durationSec']:.2f} s seamless loop (the episode length; plan in episode.json "
                "`arrangement`). Chords, classifications and confidence are copied from those bars; voicings are "
                "re-optimised so the loop seam is voiced like every other chord change.")
    else:
        line = (f"The analysed excerpt ({music['timebase']['durationSec']:.2f} s) is repeated {k}× into a "
                f"{looped['timebase']['durationSec']:.2f} s seamless loop (the episode length). Chords, "
                "classifications and confidence are unchanged; voicings are re-optimised so the loop seam is "
                "voiced like every other chord change. The excerpt itself is kept in `analysis/music.excerpt.json`.")
    if report.exists():
        text = report.read_text().split("\n## Episode length")[0]
        report.write_text(text.rstrip("\n") + f"\n\n## Episode length\n\n{line}\n")
    episode = _episode(ep)
    if episode["status"].get("analysisApproval", {}).get("approved"):
        print("note: the earlier analysis approval no longer matches music.json – the user must approve again")
    _save_episode(ep, episode)
    how = f"bars {', '.join(f'{f}-{l}' for f, l in plan['bars'])}" if plan else f"excerpt × {k}"
    print(f"arranged: {how} = {looped['timebase']['durationSec']:.3f} s loop, "
          f"{len(looped['chords'])} chord events, {len(looped['noteEvents'])} note events")
    return True


def cmd_arrange(a) -> None:
    """Excerpt -> episode loop. --bars plays bar ranges of the excerpt in order (stored in
    episode.json `arrangement`, kept by later re-arranges); --repeats N removes a stored plan."""
    from .arrangement import parse_bar_plan
    ep = _ep(a.id)
    episode = _episode(ep)
    if a.bars:
        try:
            plan = parse_bar_plan(a.bars)
        except ValueError as e:
            sys.exit(str(e))
        labels = [x.strip() for x in a.labels.split(",")] if a.labels else None
        episode["arrangement"] = {"bars": [list(r) for r in plan], **({"labels": labels} if labels else {}),
                                  "set": _now()}
        _save_episode(ep, episode)
    elif a.repeats is not None and "arrangement" in episode:
        del episode["arrangement"]
        _save_episode(ep, episode)
    if not _arrange(ep, repeats=a.repeats):
        sys.exit(1)


def cmd_crosscheck(a) -> None:
    """Score an external chord reference (analysis/crosscheck.json) against the audio, bar by
    bar, and rebuild music.json from it (PROJECT_SPEC §10). Nothing is approved by this."""
    import numpy as np
    from .verification import crosscheck as xc_mod
    ep = _ep(a.id)
    xc_file = ep / "analysis" / "crosscheck.json"
    excerpt_file = ep / "analysis" / "music.excerpt.json"
    if not xc_file.exists() or not excerpt_file.exists():
        sys.exit("needs analysis/crosscheck.json and analysis/music.excerpt.json (run `lbe analyze` first)")
    xc = read_json(xc_file)
    music = read_json(excerpt_file)
    grid = xc.get("grid")
    if grid:  # documented bar-grid correction (e.g. the downbeat estimate was 2 beats off)
        if not grid.get("basis"):
            sys.exit("crosscheck.json grid needs a basis (the evidence for the corrected bar grid)")
        t = music["tempo"]
        prev = f"offset {t.get('offsetSec', 0.0)} s at {t['bpm']} BPM"
        t["offsetSec"] = float(grid["offsetSec"])
        t["bpm"] = float(grid.get("bpm", t["bpm"]))
        t["source"] = "crosscheck grid"
        t["confidence"] = {"level": grid.get("level", "medium"), "basis": f"{grid['basis']} (analysis had {prev})",
                           "score": None, "calibrated": False}
    wav = ep / "work" / "analysis.wav"
    sha = sha256_file(wav)
    cache = ep / "work" / "analysis" / f"crosscheck_features_v{xc_mod.EVIDENCE_VERSION}_{sha[:16]}.npz"
    if cache.exists():
        feat = dict(np.load(cache))
    else:
        feat = xc_mod.audio_features(wav)
        np.savez_compressed(cache, **feat)
    tempo, dur = music["tempo"], music["timebase"]["durationSec"]
    spans = xc_mod.external_spans(xc, bpm=tempo["bpm"], offset=tempo.get("offsetSec", 0.0), dur=dur)
    ref_rests: list[tuple[float, float]] = []
    for ref in xc.get("references", []):
        decoded = read_json(ep / "analysis" / ref["file"])
        r_spans, r_rests = xc_mod.reference_spans(ref, decoded, bpm=tempo["bpm"], offset=tempo.get("offsetSec", 0.0), dur=dur)
        ref["description"] = decoded.get("source", {}).get("kind", ref["id"])
        spans = xc_mod.apply_precedence(spans, r_spans, r_rests)
        ref_rests += r_rests
    for sp in spans:
        sp["evidence"] = xc_mod.span_evidence(feat, sp["start"], sp["end"])
        sp["score"] = xc_mod.score(sp["chord"], sp["evidence"])
    t0 = read_json(ep / "work" / "import.json").get("analysisCopy", {}).get("excerpt", {}).get("start", 0.0)
    bar = 240.0 / tempo["bpm"]
    nbars = int(round((dur - tempo.get("offsetSec", 0.0)) / bar + 0.49))
    off0 = tempo.get("offsetSec", 0.0)
    ranges = [(sp["start"], sp["end"]) for sp in spans] + ref_rests
    covered = {k for k in range(1, nbars + 1)
               if any(a < off0 + k * bar - 1e-3 and b > off0 + (k - 1) * bar + 1e-3 for a, b in ranges)}
    lines = ["# Cross-check: external chord reference vs audio", "",
             f"Reference: {xc['source']['kind']}.", ""]
    for ref in xc.get("references", []):
        lines += [f"Reference `{ref['id']}`" + (f" ({ref['repeats']}× its cycle)" if ref.get("repeats", 1) > 1 else "")
                  + f", from excerpt bar {ref['firstBeatAtExcerptBar']}: {ref['description']}. {ref.get('precedence', '')}", ""]
    lines += [
             "Each external chord is scored against the audio of its bar (bass by CQT chroma and pYIN, "
             "third and chord tones from the treble chroma). Levels are rule-based agreement levels, not "
             "probabilities. **Nothing here is approved**; the owner decides at the analysis approval.", "",
             "| Bar | Ref (app bar) | Song time | External | Other ref | Audio bass | Strongest treble | 3rd | Tones | Ext | Level |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    status = {"high": "verified", "medium": "needs_review", "low": "needs_review", "conflict": "conflict"}
    for sp in spans:
        sc = sp["score"]
        m, sec = divmod(t0 + sp["start"], 60)
        third = "–" if sc["thirdOk"] is None else ("yes" if sc["thirdOk"] else "NO")
        bass = "/".join(xc_mod.NAMES[p] for p in dict.fromkeys(sc["audioBass"])) or "–"
        beat = f" (beat {sp['beat']})" if sp["beat"] != 1 else ""
        ref = sp.get("reference", "app") + (f" ({sp['appBar']})" if sp.get("appBar") else "")
        other = ", ".join(sp.get("otherReference", [])) or "–"
        ext = "–" if sc["extensionsOk"] is None else ("yes" if sc["extensionsOk"] else "NO")
        lines.append(f"| {sp['excerptBar']}{beat} | {ref} | {int(m)}:{sec:04.1f} | {sp['chord']} | {other} | {bass} | "
                     f"{' '.join(sc['topTreble'])} | {third} | {sc['coverage']:.2f} | {ext} | **{sc['level']}** |")
    missing = [k for k in range(1, nbars + 1) if k not in covered]
    counts = {lv: sum(1 for sp in spans if sp["score"]["level"] == lv) for lv in ("high", "medium", "low", "conflict")}
    lines += ["", f"Summary: {len(spans)} chord spans – high {counts['high']}, medium {counts['medium']}, "
              f"low {counts['low']}, conflict {counts['conflict']}.",
              f"Excerpt bars without external data (automatic result kept): {missing or 'none'}.", ""]
    (ep / "analysis" / "CROSSCHECK.md").write_text("\n".join(lines) + "\n")
    write_json(ep / "analysis" / "crosscheck_result.json",
               [{k: v for k, v in sp.items() if k != "evidence"} | {"evidence": {k: v for k, v in sp["evidence"].items()}}
                for sp in spans])
    covered_t = [(sp["start"], sp["end"]) for sp in spans] + ref_rests
    quiet = [q for q in xc_mod.quiet_spans(feat, bpm=tempo["bpm"], offset=tempo.get("offsetSec", 0.0), dur=dur)
             if not any(a < q[1] and b > q[0] for a, b in covered_t)]
    if ref_rests:
        with open(ep / "analysis" / "CROSSCHECK.md", "a") as fh:
            fh.write("Rests in a reference (no chord): " + ", ".join(f"{a:.2f}–{b:.2f} s" for a, b in ref_rests) + ".\n")
    if quiet:
        lines_q = ", ".join(f"{a:.2f}–{b:.2f} s" for a, b in quiet)
        with open(ep / "analysis" / "CROSSCHECK.md", "a") as fh:
            fh.write(f"Near-silent bars without reference (no chord, automatic detections dropped): {lines_q}.\n")
    decisions = xc.get("ownerDecisions", [])
    if decisions:
        with open(ep / "analysis" / "CROSSCHECK.md", "a") as fh:
            for d in decisions:
                fh.write(f"\nOwner decision {d['date']}: \"{d['quote']}\" – {d['effect']} "
                         f"(applies to levels: {', '.join(d['appliesTo'])}).\n")
    merged = xc_mod.merge_external(music, spans, xc, date=_now(), quiet=quiet + ref_rests)
    errs = validate_music(merged)
    if errs:
        sys.exit("cross-checked music.json is invalid:\n  " + "\n  ".join(errs[:10]))
    write_json(ep / "analysis" / "music.crosschecked.json", merged)
    print(f"cross-check: {len(spans)} spans – " + ", ".join(f"{k} {v}" for k, v in counts.items())
          + f"; bars without reference: {missing or 'none'}")
    print(f"written: {ep.relative_to(ROOT)}/analysis/CROSSCHECK.md")
    episode = _episode(ep)
    if episode["status"].get("analysisApproval", {}).get("approved"):
        print("note: music.json changes – the analysis approval no longer matches and must be given again")
    _arrange(ep, repeats=None)
    print("⏸ STOP: the owner must review the cross-check and approve the analysis before anything is rendered.")


def cmd_chordchart(a) -> None:
    """Owner-facing chord chart PNG of music.json (build/<id>_akkorde.png)."""
    from .chordchart import chord_chart, german_key
    ep = _ep(a.id)
    music = _read(ep, "music.json")
    episode = _episode(ep)
    start = read_json(ep / "work" / "import.json").get("analysisCopy", {}).get("excerpt", {}).get("start", 0.0) \
        if (ep / "work" / "import.json").exists() else 0.0
    xc = ep / "analysis" / "crosscheck.json"
    labels = read_json(xc).get("barLabels") if xc.exists() else None
    out = Path(a.out) if a.out else ep / "build" / f"{a.id}_akkorde.png"
    title = f"{episode.get('title') or a.id} – Akkorde"
    chord_chart(music, out, song_start=start, title=title, bar_labels=labels,
                key_text=german_key(music["key"]["tonic"], music["key"]["mode"]))
    print(f"chord chart: {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")


def cmd_compare(a) -> None:
    """Internal listening comparison: original excerpt + reconstruction together, chord on screen.
    Contains original audio: written to build/review/ (git-ignored), never exported."""
    from .review import comparison_videos
    ep = _ep(a.id)
    music = _read(ep, "music.json")
    recon = ep / "build" / "audio" / "reconstruction.wav"
    orig = ep / "work" / "analysis.wav"
    if not recon.exists() or not orig.exists():
        sys.exit("needs work/analysis.wav (lbe import) and build/audio/reconstruction.wav (lbe audio)")
    meta = read_json(ep / "build" / "audio" / "audio-meta.json")
    if meta.get("musicRevision") != music.get("revision"):
        sys.exit("the reconstruction is older than music.json – run `lbe build` and `lbe audio` first")
    start = read_json(ep / "work" / "import.json").get("analysisCopy", {}).get("excerpt", {}).get("start", 0.0)
    label = a.label or f"Revision {music.get('revision')}"
    outs = comparison_videos(orig, recon, music, ep / "build" / "review", song_start=start, label=label,
                             stem=f"{a.id}_vergleich")
    for o in outs:
        print(f"comparison (INTERN, contains original audio): {o.relative_to(ROOT)}")


def cmd_soundcompare(a) -> None:
    """Measured comparison of the reconstruction's sound with the original section (numbers only,
    no audio is written to the repository): episodes/<id>/SOUND_COMPARE.md."""
    from .audio.compare import BANDS, compare
    from .review import arranged_original
    ep = _ep(a.id)
    music = _read(ep, "music.json")
    recon, orig = ep / "build" / "audio" / "reconstruction.wav", ep / "work" / "analysis.wav"
    if not recon.exists() or not orig.exists():
        sys.exit("needs work/analysis.wav (lbe import) and build/audio/reconstruction.wav (lbe audio)")
    meta = read_json(ep / "build" / "audio" / "audio-meta.json")
    if meta.get("musicRevision") != music.get("revision"):
        sys.exit("the reconstruction is older than music.json – run `lbe build` and `lbe audio` first")
    (ep / "work" / "sound").mkdir(parents=True, exist_ok=True)
    o = arranged_original(orig, music, ep / "work" / "sound" / "original_arranged.wav")
    c = compare(o, recon, music)
    O, R, D = c["original"], c["reconstruction"], c["reconstructionMinusOriginal"]
    lines = [f"# Sound comparison – {a.id} (preset `{meta['preset']}`)", "",
             f"Reconstruction revision {music['revision']} vs. the original section in the same bar order. "
             f"Caveat: {c['caveat']}. Guide values, not a match score.", "",
             "| Measure | Original | Reconstruction | Difference |", "|---|---|---|---|"]
    for k in BANDS:
        lines.append(f"| band {k} (dB of total, harmonic part) | {O['bandsDb'][k]} | {R['bandsDb'][k]} | {D['bandsDb'][k]:+} |")
    lines.append(f"| centroid above 250 Hz (Hz) | {O['centroidHz']} | {R['centroidHz']} | {D['centroidHz']:+} |")
    for k in O["widthDb"]:
        lines.append(f"| stereo width {k} (side/mid dB) | {O['widthDb'][k]} | {R['widthDb'][k]} | {D['widthDb'][k]:+} |")
    if O.get("stopTailDb"):
        lines.append(f"| level 0.25–0.6 s into the stops (dB) | {O['stopTailDb']} | {R['stopTailDb']} | – |")
    (ep / "SOUND_COMPARE.md").write_text("\n".join(lines) + "\n")
    print(f"written: {(ep / 'SOUND_COMPARE.md').relative_to(ROOT)}")


def cmd_approve(a, which: str) -> None:
    ep = _ep(a.id)
    episode = _episode(ep)
    if not a.by:
        sys.exit("--by <name of the approving person> is required")
    rec = {"approved": True, "by": a.by, "at": _now(), "note": a.note or ""}
    if which == "analysis":
        rec["musicSha256"] = sha256_file(ep / "music.json")
        episode["status"]["analysisApproval"] = rec
        episode["status"]["phase"] = "analysis-approved"
    else:
        info = ep / "build" / "render-info.preview.json"
        if not info.exists():
            sys.exit("no preview render found – render and QA the preview first")
        ri = read_json(info)
        if ri["musicSha256"] != sha256_file(ep / "music.json"):
            sys.exit("music.json changed after the preview was rendered – render a new preview first")
        rec["previewVideoSha256"] = sha256_file(ROOT / ri["output"])
        episode["status"]["previewApproval"] = rec
        episode["status"]["phase"] = "preview-approved"
    _save_episode(ep, episode)
    _print(rec)


def cmd_build(a) -> None:
    from .arrangement import build_from_progression
    from .midi import export_midi
    ep = _ep(a.id)
    episode = _episode(ep)
    prog = ep / "progression.json"
    if prog.exists():
        music = build_from_progression(read_json(prog))
        write_json(ep / "music.json", music)
        src = "progression.json"
    elif (ep / "music.json").exists():
        music = _read(ep, "music.json")
        src = "music.json (analysis)"
        if not episode.get("internalTest") and not episode["status"].get("analysisApproval", {}).get("approved"):
            print("note: analysis not approved yet – build is allowed, rendering is not")
    else:
        sys.exit("neither progression.json nor music.json found")
    errs = validate_music(music)
    if errs:
        _print(errs)
        sys.exit("music.json failed validation")
    (ep / "build").mkdir(exist_ok=True)
    export_midi(music, ep / "build" / "reconstruction.mid")
    print(f"built from {src}: {len(music['chords'])} chords, {len(music['noteEvents'])} notes, "
          f"{music['timebase']['durationSec']:.3f} s – valid; MIDI at build/reconstruction.mid")


def cmd_audio(a) -> None:
    from .audio import render_audio
    ep = _ep(a.id)
    episode = _episode(ep)
    preset = a.preset or episode.get("soundPreset", "signature_emotional")
    melody_free = episode.get("format") == "guess-the-song"
    overlay = episode.get("vocalOverlay")  # original vocals: only by the owner's recorded decision
    if overlay and not overlay.get("decision"):
        sys.exit("vocalOverlay needs the owner's decision recorded in its 'decision' field")
    layers = episode.get("originalLayers")  # original stems: only by the owner's recorded decision
    if layers and not layers.get("decision"):
        sys.exit("originalLayers needs the owner's decision recorded in its 'decision' field")
    ex0 = read_json(ep / "work" / "import.json").get("analysisCopy", {}).get("excerpt", {}).get("start", 0.0) if layers else 0.0
    meta = render_audio(_read(ep, "music.json"), ep / "build" / "audio", preset=preset, forbid_melody=melody_free,
                        vocal_overlay=overlay, ep_dir=ep, original_layers=layers, excerpt_song_start=ex0,
                        layer_sections=episode.get("layerSections"))
    _print({"file": meta["file"], "renderSeconds": meta["renderSeconds"], "qa": {k: v.get("status") for k, v in meta["qa"].items() if isinstance(v, dict)},
            "overall": meta["qa"]["overall"],
            "vocalOverlay": ({k: meta["vocalOverlay"][k] for k in ("from", "to", "gainDb")} if meta["vocalOverlay"] else None),
            "originalLayers": ([{k: x[k] for k in ("id", "from", "gainDb")} for x in meta["originalLayers"]["layers"]]
                               if meta.get("originalLayers") else None)})


def cmd_storyboard(a) -> None:
    from .quiz import validate_quiz
    from .storyboard import build_storyboard, storyboard_markdown
    ep = _ep(a.id)
    episode = _episode(ep)
    fmt = episode.get("format", "guess-the-song")
    if not (ROOT / "config" / "formats" / f"{fmt}.json").exists():
        sys.exit(f"format '{fmt}' has no storyboard template yet (implemented: guess-the-song); see docs/ARCHITECTURE.md")
    music = _read(ep, "music.json")
    sb = build_storyboard(music, episode, _read(ep, "creative.json"))
    errs, warns = validate_quiz(sb["quiz"], fmt=episode.get("format", "guess-the-song"), music=music)
    write_json(ep / "storyboard.json", sb)
    (ep / "storyboard.md").write_text(storyboard_markdown(sb))
    print(f"storyboard: {len(sb['scenes'])} scenes; quiz errors {len(errs)}, warnings {len(warns)}")
    for e in errs:
        print("  ERROR", e)
    for w in warns:
        print("  warning", w)
    if errs:
        sys.exit(1)


def cmd_render(a) -> None:
    from .render import ApprovalError, remux_episode, render_episode
    try:
        if getattr(a, "remux", False):
            info = remux_episode(_ep(a.id), preset=a.preset)
        else:
            info = render_episode(_ep(a.id), preset=a.preset, frames=a.frames)
    except ApprovalError as e:
        sys.exit(f"⏸ {e}")
    _print(info)


def cmd_qa(a) -> None:
    from .qa import run_qa
    r = run_qa(_ep(a.id), a.preset, sheets=not a.no_sheets)
    print(f"QA {a.preset}: {r['overall']} {r['counts']} -> episodes/{a.id}/qa/{a.preset}/qa-report.md")
    for c in r["checks"]:
        if c["status"] in ("FAIL", "WARNING"):
            print(f"  {c['status']:8s} {c['name']}: {c['value']}")


def cmd_stills(a) -> None:
    from .render.manifest import build_manifest
    ep = _ep(a.id)
    man = build_manifest(_read(ep, "music.json"), _read(ep, "storyboard.json"), _episode(ep), preset=a.preset)
    mpath = ep / "build" / f"manifest.{a.preset}.json"
    write_json(mpath, man)
    out = ep / "qa" / "stills"
    subprocess.run(["node", "visual/render.mjs", "stills", str(mpath), str(out), a.frames], cwd=ROOT, check=True)


def _chord_table(music: dict) -> str:
    from .theory import to_display
    lines = ["| # | Start (s) | End (s) | Bar.beat | Chord | Function | Bass | Voicing (low → high) | Classification | Confidence | Status |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(music["chords"]):
        fn = c.get("function", {})
        voicing = " ".join(v.get("display", to_display(v["name"])) for v in sorted(c.get("voicing", []), key=lambda v: v["midi"]))
        pos = c.get("position", {})
        bb = f"{pos.get('bar', '')}.{pos.get('beat', '')}" if pos else ""
        lines.append(f"| {i + 1} | {c['start']:.3f} | {c['end']:.3f} | {bb} | {to_display(c['symbol'])} | {to_display(fn.get('roman', ''))} "
                     f"{'(borrowed from ' + to_display(fn['borrowedFrom']) + ')' if fn.get('borrowed') else ''} | {to_display(c['bass'])} | {voicing} | "
                     f"{c['classification']} | {c['confidence']['level']} | {c['verification']['status']} |")
    return "\n".join(lines) + "\n"


def _social(episode: dict, creative: dict) -> str:
    soc = creative.get("social") or {}
    hook = creative.get("hook", "")
    q = creative.get("question", "")
    tags = soc.get("hashtags") or ["#guessthesong", "#musictheory", "#chords", "#piano", "#musicquiz"]
    test = episode.get("internalTest")
    out = [f"# Social media copy – {episode['id']}", ""]
    if test:
        out += ["**INTERNAL TEST – NOT FOR PUBLISHING.**", ""]
    out += ["English public copy. Drafts – review before posting. No invented statistics, no scoring.", "",
            "## TikTok caption", "", soc.get("tiktok", f"{hook} {q} Answer at the reveal. 🎹"), "",
            "## Hashtags", "", " ".join(tags), "",
            "## Title suggestions", ""] + [f"- {t}" for t in soc.get("titles", [hook, f"{q} (chords only)"])] + [
            "", "## Instagram Reels caption", "", soc.get("reels", f"{hook} Chords only – can you name it before the reveal?"), "",
            "## YouTube Shorts", "", f"Title: {soc.get('shortsTitle', hook)}", "",
            f"Description: {soc.get('shortsDescription', q + ' Chords re-played and visualised as horizontal voice leading by letsbreakdown.adrian.')}", ""]
    return "\n".join(out)


def cmd_package(a) -> None:
    """Delivery folder (PROJECT_SPEC §28). Original source audio is never copied into it."""
    ep = _ep(a.id)
    episode = _episode(ep)
    final = ep / "exports" / f"{a.id}_final.mp4"
    report = ep / "qa" / "final" / "qa-report.json"
    if not final.exists() or not report.exists():
        sys.exit("final render and final QA are required before packaging")
    qa = read_json(report)
    if qa["videoSha256"] != sha256_file(final):
        sys.exit("final MP4 changed after QA – run `lbe qa --preset final` again")
    if qa["overall"] == "FAIL":
        sys.exit("final QA has FAIL checks – fix them first")
    if not episode.get("internalTest") and not episode["status"].get("previewApproval", {}).get("approved"):
        sys.exit("preview not approved")
    out = EXPORTS_DIR / a.id
    if out.exists():
        shutil.rmtree(out)
    d = {k: out / k for k in ("video", "audio", "visual", "social", "docs", "source")}
    for p in d.values():
        p.mkdir(parents=True)
    music = _read(ep, "music.json")
    creative = _read(ep, "creative.json")
    man = read_json(ep / "build" / "manifest.final.json")
    # video: one 9:16 master serves TikTok, Reels and Shorts (same spec); preview alongside
    shutil.copy2(final, d["video"] / f"{a.id}_master_{man['width']}x{man['height']}_{man['fps']}fps.mp4")
    prev = ep / "exports" / f"{a.id}_preview.mp4"
    if prev.exists():
        shutil.copy2(prev, d["video"] / f"{a.id}_preview_540x960.mp4")
    (d["video"] / "PLATFORMS.md").write_text(
        "# Platform versions\n\nTikTok, Instagram Reels and YouTube Shorts all accept the same 9:16 1080x1920 H.264/AAC master, "
        "so one master file is delivered instead of three identical copies. Texts sit inside the shared master safe zone "
        "(config/platforms/safe-zones.json).\n\nPlatform upload previews: NOT TESTED (needs the channel accounts).\n")
    # audio
    ab = ep / "build" / "audio"
    for f in ("reconstruction.wav", "audio-meta.json"):
        if (ab / f).exists():
            shutil.copy2(ab / f, d["audio"] / f)
    if (ep / "build" / "reconstruction.mid").exists():
        shutil.copy2(ep / "build" / "reconstruction.mid", d["audio"] / f"{a.id}.mid")
    presets = read_json(ROOT / "config" / "audio" / "instruments.json")
    sp = episode.get("soundPreset", "signature_emotional")
    write_json(d["audio"] / "instrument-preset.json", {"preset": sp, **presets.get(sp, {})})
    # visual: cover / thumbnail from the hook (never the answer), palette, logos
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", str(final), "-frames:v", "1", str(d["visual"] / "cover.png")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(d["visual"] / "cover.png"), "-vf", "scale=540:960", str(d["visual"] / "thumbnail.jpg")], check=True)
    write_json(d["visual"] / "palette.json", man["palette"])
    logos = ROOT / "assets" / "logos"
    if logos.exists():
        shutil.copytree(logos, d["visual"] / "logos")
    # social
    (d["social"] / "captions.md").write_text(_social(episode, creative))
    # docs
    (d["docs"] / "chords.md").write_text(f"# Chord table – {a.id}\n\nKey: {music['key']['tonic']} {music['key']['mode']} · "
                                         f"{music['tempo']['bpm']} BPM\n\n" + _chord_table(music))
    for src, name in ((ep / "storyboard.md", "storyboard.md"), (ep / "qa" / "final" / "qa-report.md", "qa-report-final.md"),
                      (report, "qa-report-final.json"), (ep / "qa" / "preview" / "qa-report.md", "qa-report-preview.md"),
                      (ep / "build" / "render-info.final.json", "render-info-final.json"),
                      (ep / "build" / "render-info.preview.json", "render-info-preview.json"),
                      (ep / "analysis" / "ANALYSIS_REPORT.md", "analysis-report.md")):
        if src.exists():
            shutil.copy2(src, d["docs"] / name)
    for sheet in sorted((ep / "qa" / "final").glob("contact_sheet_*.png")):
        shutil.copy2(sheet, d["docs"] / sheet.name)
    r = episode.get("rights", {})
    (d["docs"] / "RIGHTS.md").write_text("\n".join([
        f"# Rights record – {a.id}", "",
        "Documentation, not legal clearance (PROJECT_SPEC §27). Publishing decisions stay with the channel owner.", "",
        *[f"- **{k}**: {v}" for k, v in r.items()], "",
        ("- Audio in the video: re-synthesised by the lbe engine from chord/voicing data, PLUS ORIGINAL RECORDED VOCALS "
         f"(separated stem, {episode['vocalOverlay'].get('stem')}) from section {episode['vocalOverlay'].get('fromSection')} "
         "to the end, by the owner's decision (episode.json vocalOverlay). This use is NOT cleared; Content ID matching "
         "is likely (mute, block or revenue to the rights holder)." if episode.get("vocalOverlay") else
         ("- Audio in the video: re-synthesised by the lbe engine from chord/voicing data, PLUS ORIGINAL RECORDED AUDIO "
          "(separated stems: " + "; ".join(f"{L['id']} in {', '.join(L['sections'])}" for L in episode["originalLayers"]["layers"])
          + ") by the owner's decision (episode.json originalLayers). This use is NOT cleared; Content ID matching is "
          "likely (mute, block or revenue to the rights holder)." if episode.get("originalLayers") else
         "- Audio in the video: re-synthesised by the lbe engine from chord/voicing data; no original recording or stem is used.")),
        "- Reconstructed chords and arrangements of existing songs can still be protected material: check before publishing.",
        "- Album covers / artist photos: none used.", "- A length over 60 s does not guarantee monetisation.", ""]))
    srcs = [f"- Music source: {json.dumps(music.get('source', {}), ensure_ascii=False)}"]
    (d["docs"] / "SOURCES.md").write_text("# Sources\n\n" + "\n".join(srcs) + "\n")
    # source: episode configuration and reproducible production files
    for f in ("episode.json", "creative.json", "music.json", "storyboard.json", "progression.json"):
        if (ep / f).exists():
            shutil.copy2(ep / f, d["source"] / f)
    shutil.copy2(ep / "build" / "manifest.final.json", d["source"] / "manifest.final.json")
    (out / "README.md").write_text("\n".join([
        f"# {a.id} – delivery package", "",
        "INTERNAL TEST – NOT FOR PUBLISHING" if episode.get("internalTest") else "", "",
        f"- Final QA: **{qa['overall']}** ({', '.join(f'{k} {v}' for k, v in qa['counts'].items())})",
        "- `video/` master + preview · `audio/` reconstruction WAV, MIDI, preset · `visual/` cover, thumbnail, palette, logos",
        "- `social/` caption drafts · `docs/` chords, storyboard, QA, render info, rights, sources · `source/` reproducible inputs",
        ("- The source file is not part of this package, but the master video and audio/reconstruction.wav CONTAIN "
         "ORIGINAL VOCALS (owner decision, use not cleared – see docs/RIGHTS.md)." if episode.get("vocalOverlay")
         else "- The source file is not part of this package, but the master video and audio/reconstruction.wav CONTAIN "
         "ORIGINAL RECORDED AUDIO (owner decision, use not cleared – see docs/RIGHTS.md)." if episode.get("originalLayers")
         else "- Original source audio is not part of this package."), ""]))
    episode["status"]["phase"] = "packaged"
    episode["status"]["package"] = {"dir": str(out.relative_to(ROOT)), "at": _now(), "qaOverall": qa["overall"]}
    _save_episode(ep, episode)
    print(f"packaged -> {out.relative_to(ROOT)}/ (QA overall {qa['overall']})")


def cmd_status(a) -> None:
    ep = _ep(a.id)
    episode = _episode(ep)
    st = episode["status"]
    music = ep / "music.json"
    out = {"id": a.id, "internalTest": episode.get("internalTest", False), "phase": st.get("phase"),
           "analysisApproved": st.get("analysisApproval", {}).get("approved", False),
           "previewApproved": st.get("previewApproval", {}).get("approved", False),
           "musicJson": music.exists(), "audio": (ep / "build" / "audio" / "reconstruction.wav").exists(),
           "storyboard": (ep / "storyboard.json").exists()}
    if music.exists() and out["analysisApproved"]:
        out["musicUnchangedSinceApproval"] = st["analysisApproval"].get("musicSha256") == sha256_file(music)
    for p in ("preview", "final", "final30"):
        rep = ep / "qa" / p / "qa-report.json"
        if rep.exists():
            out[f"qa_{p}"] = read_json(rep)["overall"]
    _print(out)


def cmd_test_episode(a) -> None:
    ns = argparse.Namespace(id=TEST_EPISODE, preset=None, frames=None, no_sheets=False)
    cmd_build(ns)
    cmd_audio(ns)
    cmd_storyboard(ns)
    for p in (["preview"] if not a.final else ["preview", "final"]):
        ns.preset = p
        cmd_render(ns)
        cmd_qa(ns)


def cmd_reference(a) -> None:
    from .reference import analyze_reference
    video = Path(a.video)
    out = Path(a.out) if a.out else ROOT / "docs" / "reference" / video.stem
    r = analyze_reference(video, out, interval=a.interval)
    _print({k: r[k] for k in ("durationSec", "size", "fps", "sceneCuts", "motion", "colour", "frames", "contactSheets")})
    print(f"measurements + contact sheets in {out}; the written report goes to docs/REFERENCE_ANALYSIS.md")


def cmd_benchmark(a) -> None:
    from .analysis.benchmark import run_all
    r = run_all(ROOT / "docs" / "benchmarks" / "chord_benchmark.json", keep_dir=a.keep)
    _print({"meanChordScores": r["meanChordScores"], "keyAccuracy": r["keyAccuracy"], "meanNoteF1": r["meanNoteF1"],
            "confidenceByLevel": r["confidenceByLevel"]})


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="lbe", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("env").set_defaults(fn=cmd_env)
    s = sub.add_parser("new")
    s.add_argument("id")
    s.add_argument("--format", default="guess-the-song",
                   choices=["guess-the-song", "building-the-chord", "guess-the-next-chord", "major-or-minor", "guess-the-decade", "what-if"])
    s.add_argument("--artist")
    s.add_argument("--title")
    s.add_argument("--section", default="")
    s.add_argument("--difficulty", default="medium", choices=["easy", "medium", "hard"])
    s.add_argument("--mood", default="emotional")
    s.add_argument("--sound", default="signature_emotional")
    s.add_argument("--internal-test", action="store_true")
    s.set_defaults(fn=cmd_new)
    s = sub.add_parser("import")
    s.add_argument("id")
    s.add_argument("file")
    s.add_argument("--start", type=float)
    s.add_argument("--end", type=float)
    s.set_defaults(fn=cmd_import)
    s = sub.add_parser("analyze")
    s.add_argument("id")
    s.add_argument("--no-essentia", action="store_true")
    s.add_argument("--no-basic-pitch", action="store_true")
    s.set_defaults(fn=cmd_analyze)
    s = sub.add_parser("compare")
    s.add_argument("id")
    s.add_argument("--label")
    s.set_defaults(fn=cmd_compare)
    s = sub.add_parser("soundcompare")
    s.add_argument("id")
    s.set_defaults(fn=cmd_soundcompare)
    s = sub.add_parser("chordchart")
    s.add_argument("id")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_chordchart)
    s = sub.add_parser("crosscheck")
    s.add_argument("id")
    s.set_defaults(fn=cmd_crosscheck)
    s = sub.add_parser("arrange")
    s.add_argument("id")
    s.add_argument("--repeats", type=int, help="override the automatic whole-number repeat count")
    s.add_argument("--bars", help="bar ranges of the excerpt in playing order, e.g. 18-33,18-33,34-37")
    s.add_argument("--labels", help="section labels for --bars, comma-separated (English)")
    s.set_defaults(fn=cmd_arrange)
    for which in ("analysis", "preview"):
        s = sub.add_parser(f"approve-{which}")
        s.add_argument("id")
        s.add_argument("--by", required=True, help="name of the person who approved in the conversation")
        s.add_argument("--note")
        s.set_defaults(fn=lambda a, w=which: cmd_approve(a, w))
    for name, fn in (("build", cmd_build), ("storyboard", cmd_storyboard), ("package", cmd_package), ("status", cmd_status)):
        s = sub.add_parser(name)
        s.add_argument("id")
        s.set_defaults(fn=fn)
    s = sub.add_parser("audio")
    s.add_argument("id")
    s.add_argument("--preset")
    s.set_defaults(fn=cmd_audio)
    s = sub.add_parser("render")
    s.add_argument("id")
    s.add_argument("--preset", default="preview", choices=["preview", "final", "final30"])
    s.add_argument("--frames", help="a-b (partial render for checks)")
    s.add_argument("--remux", action="store_true", help="audio changed only: keep the video stream, mux the new WAV")
    s.set_defaults(fn=cmd_render)
    s = sub.add_parser("qa")
    s.add_argument("id")
    s.add_argument("--preset", default="preview", choices=["preview", "final", "final30"])
    s.add_argument("--no-sheets", action="store_true")
    s.set_defaults(fn=cmd_qa)
    s = sub.add_parser("stills")
    s.add_argument("id")
    s.add_argument("--frames", required=True, help="comma-separated frame numbers")
    s.add_argument("--preset", default="final")
    s.set_defaults(fn=cmd_stills)
    s = sub.add_parser("test-episode")
    s.add_argument("--final", action="store_true", help="also render and QA the final master")
    s.set_defaults(fn=cmd_test_episode)
    s = sub.add_parser("reference")
    s.add_argument("video")
    s.add_argument("--out")
    s.add_argument("--interval", type=float, default=0.5)
    s.set_defaults(fn=cmd_reference)
    s = sub.add_parser("benchmark")
    s.add_argument("--keep", help="keep benchmark audio in this folder")
    s.set_defaults(fn=cmd_benchmark)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
