"""Video QA on the actual exported MP4 (PROJECT_SPEC §26, with §19–21).

Every check measures the delivered file, not the intent. Status values:
PASS / WARNING / FAIL / NOT TESTED. A check is PASS only if it actually ran.

Checks
------
container      ffprobe: duration, resolution, fps, codecs, pixel format, audio format
audio_match    MP4 audio vs. approved reconstruction.wav (cross-correlation offset, level)
audio_master   loudness and true peak after AAC encoding
av_sync        video chord-onset frames (measured flash at the playhead) vs. expected
               frames, combined with the measured audio offset
black_frames   visually empty frames (sampled)
frozen_frames  ffmpeg freezedetect (the stage scrolls continuously, so no freezes expected)
loop_seam      last frame -> first frame difference vs. typical frame-to-frame difference
safe_zone      bright pixels inside the platform UI bands (heuristic)
contact_sheet  frames at chord changes, scene starts and every 5 s, for human review
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np

from ..data import read_json, sha256_file, write_json
from ..paths import ROOT

STATUS_ORDER = {"FAIL": 3, "WARNING": 2, "NOT TESTED": 1, "PASS": 0}
TIME_EPS = 1e-4  # mirrors visual/src/engine/time.ts: tolerance for 6-decimal stored times


def first_frame_at_or_after(t: float, fps: int) -> int:
    return max(0, int(math.ceil((t - TIME_EPS) * fps)))
REF_W, REF_H = 1080, 1920


def _check(cid: str, name: str, status: str, value=None, threshold=None, detail: str = "") -> dict:
    return {"id": cid, "name": name, "status": status, "value": value, "threshold": threshold, "detail": detail}


# --------------------------------------------------------------------------- decoding helpers

def probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def _fps_of(stream: dict) -> float:
    num, den = stream["r_frame_rate"].split("/")
    return float(num) / float(den)


def decode_gray(path: Path, *, crop: tuple[int, int, int, int] | None = None, scale: tuple[int, int] | None = None,
                fps: float | None = None) -> np.ndarray:
    """Decode the video to a uint8 array (frames, h, w). crop = (w, h, x, y) in output pixels."""
    vf = []
    if fps:
        vf.append(f"fps={fps}")
    if crop:
        vf.append("crop={}:{}:{}:{}".format(*crop))
    if scale:
        vf.append(f"scale={scale[0]}:{scale[1]}:flags=area")
    vf.append("format=gray")
    w, h = (scale if scale else (crop[0], crop[1]) if crop else (None, None))
    if w is None:
        st = next(s for s in probe(path)["streams"] if s["codec_type"] == "video")
        w, h = st["width"], st["height"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", ",".join(vf), "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def decode_audio(path: Path, sr: int = 48000) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-ac", "2", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


# --------------------------------------------------------------------------- checks

def check_container(info: dict, manifest: dict, wav_sec: float) -> list[dict]:
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    res = []
    if v is None:
        return [_check("container.video", "Video stream present", "FAIL", detail="no video stream")]
    fps = _fps_of(v)
    res.append(_check("container.resolution", "Resolution", "PASS" if (v["width"], v["height"]) == (manifest["width"], manifest["height"]) else "FAIL",
                      f"{v['width']}x{v['height']}", f"{manifest['width']}x{manifest['height']}"))
    res.append(_check("container.fps", "Frame rate", "PASS" if abs(fps - manifest["fps"]) < 1e-3 else "FAIL", round(fps, 3), manifest["fps"]))
    nb = int(v.get("nb_frames", 0))
    res.append(_check("container.frames", "Frame count", "PASS" if nb == manifest["durationInFrames"] else "FAIL", nb, manifest["durationInFrames"]))
    res.append(_check("container.codec", "Video codec / pixel format",
                      "PASS" if v["codec_name"] == "h264" and v.get("pix_fmt") == "yuv420p" else "FAIL",
                      f"{v['codec_name']} {v.get('pix_fmt')} {v.get('profile', '')}", "h264 yuv420p"))
    vdur = nb / fps if nb else float(v.get("duration", 0))
    one = 1.0 / fps
    res.append(_check("container.duration", "Video duration vs. audio length",
                      "PASS" if abs(vdur - wav_sec) <= one + 1e-6 else ("WARNING" if abs(vdur - wav_sec) < 0.1 else "FAIL"),
                      round(vdur, 4), f"{wav_sec:.4f} s ± 1 frame"))
    target = 66.0
    res.append(_check("container.length", "Length in format window 61–70 s (target 66 s)",
                      "PASS" if 61 <= vdur <= 70 else "FAIL", round(vdur, 2), "61–70 s"))
    if a is None:
        res.append(_check("container.audio", "Audio stream present", "FAIL", detail="no audio stream"))
    else:
        ok = a["codec_name"] == "aac" and int(a["sample_rate"]) == 48000 and int(a["channels"]) == 2
        res.append(_check("container.audio", "Audio codec", "PASS" if ok else "FAIL",
                          f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch {int(a.get('bit_rate', 0)) // 1000} kb/s", "aac 48000 Hz 2 ch"))
        adur = float(a.get("duration", 0))
        res.append(_check("container.audio_duration", "Audio duration", "PASS" if abs(adur - wav_sec) < 0.05 else "WARNING",
                          round(adur, 4), f"{wav_sec:.4f} s ± 50 ms"))
    sar = v.get("sample_aspect_ratio", "1:1")
    ratio = v["width"] / v["height"]
    res.append(_check("container.aspect", "Aspect ratio 9:16, square pixels",
                      "PASS" if abs(ratio - 9 / 16) < 1e-3 and sar in ("1:1", "0:1") else "FAIL", f"{v['width']}:{v['height']} SAR {sar}", "9:16, SAR 1:1"))
    res.append(_check("container.color", "Colour tagging (BT.709, TV range)",
                      "PASS" if v.get("color_space") == "bt709" and v.get("color_range") == "tv" else "WARNING",
                      f"{v.get('color_space')} / {v.get('color_range')}", "bt709 / tv",
                      "untagged or full-range video can shift colours on phones"))
    fmt = info["format"]
    res.append(_check("container.faststart", "moov atom before mdat (fast start)", "PASS" if _moov_first(Path(fmt["filename"])) else "WARNING"))
    _ = target
    return res


def check_integrity(path: Path) -> list[dict]:
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"], capture_output=True, text=True)
    errs = [ln for ln in out.stderr.splitlines() if ln.strip()]
    return [_check("container.integrity", "Full decode without errors (ffmpeg)", "PASS" if out.returncode == 0 and not errs else "FAIL",
                   len(errs), "0 decoder errors", "; ".join(errs[:3]))]


def check_music_and_quiz(ep: Path, rinfo: dict, manifest: dict) -> list[dict]:
    """§26.1 / §26.2 checks that can be automated; the rest is listed as NOT TESTED."""
    from ..data import ValidationError, validate_music
    from ..quiz import validate_quiz
    music = read_json(ep / "music.json")
    res = []
    try:
        warns = validate_music(music)
        res.append(_check("music.validation", "music.json schema + semantic validation (names, octaves, bass, inversions, voices)",
                          "PASS" if not warns else "WARNING", len(warns), "0 errors", "; ".join(warns[:3])))
    except ValidationError as e:
        res.append(_check("music.validation", "music.json schema + semantic validation", "FAIL", len(e.args[0]), "0 errors", "; ".join(e.args[0][:3])))
    same = rinfo.get("musicSha256") == sha256_file(ep / "music.json")
    res.append(_check("music.render_source", "Video was rendered from the current music.json", "PASS" if same else "FAIL",
                      rinfo.get("musicSha256", "")[:12], sha256_file(ep / "music.json")[:12]))
    m_chords = [(round(c["start"], 6), c["symbol"]) for c in music["chords"]]
    v_chords = [(round(c["start"], 6), c["symbol"]) for c in manifest["music"]["chords"]]
    res.append(_check("music.manifest_match", "Chord names + timestamps in the video = music.json", "PASS" if m_chords == v_chords else "FAIL",
                      len(v_chords), f"{len(m_chords)} identical events"))
    episode = read_json(ep / "episode.json")
    if not episode.get("internalTest"):
        appr = episode["status"].get("analysisApproval", {})
        res.append(_check("music.approval", "Analysis approved and unchanged since approval",
                          "PASS" if appr.get("approved") and appr.get("musicSha256") == sha256_file(ep / "music.json") else "FAIL"))
    quiz = manifest.get("quiz") or {}
    if quiz:
        errs, warns = validate_quiz(quiz, fmt=episode.get("format", "guess-the-song"), music=music)
        quiz_rules = ("Quiz rules, comments mode (no options, no reveal, a question, no melody, no scoring, banned phrasing)"
                      if quiz.get("answerMode", "options") != "options" else
                      "Quiz rules (2–4 options, one correct, reveal 10–15 s, no melody, no scoring, banned phrasing)")
        res.append(_check("quiz.validation", quiz_rules,
                          "FAIL" if errs else ("WARNING" if warns else "PASS"), len(errs), "0 errors", "; ".join(errs + warns)[:300]))
        audio_voices = {n["voiceId"] for n in music["noteEvents"]}
        roles = {v["id"]: v["role"] for v in music["voices"]}
        melody = [v for v in audio_voices if roles.get(v) == "melody"]
        vo = episode.get("vocalOverlay")
        ol = episode.get("originalLayers")
        if vo and not melody:   # original vocals mixed in by the owner's recorded decision
            res.append(_check("quiz.no_melody", "No melody voice in the Guess-the-Song audio", "WARNING", 1, "0",
                              "synth voices have no melody, but the original vocals are mixed in from section "
                              f"{vo.get('fromSection')} by the owner's decision (deviation from brief 13.2)"))
        elif ol and not melody:  # original stems (riff, band, vocals) by the owner's recorded decision
            res.append(_check("quiz.no_melody", "No melody voice in the Guess-the-Song audio", "WARNING", 1, "0",
                              "synth voices have no melody, but original stems are mixed in by the owner's decision ("
                              + "; ".join(f"{L['id']} in {', '.join(L['sections'])}" for L in ol["layers"])
                              + "; deviation from brief 13.2)"))
        else:
            res.append(_check("quiz.no_melody", "No melody voice in the Guess-the-Song audio", "PASS" if not melody else "FAIL", len(melody), "0"))
        res.append(_check("quiz.facts", "Song title / artist spelling, release year, plausibility of wrong answers", "NOT TESTED",
                          detail="needs a human check against reliable sources" if not episode.get("internalTest") else "internal test uses fake labels"))
    res.append(_check("music.explanations", "Correctness of on-screen explanations", "NOT TESTED",
                      detail="captions are generated from the chord functions; wording needs human review"))
    return res


def _moov_first(path: Path) -> bool:
    with open(path, "rb") as fh:
        pos = 0
        size = path.stat().st_size
        while pos < size:
            fh.seek(pos)
            hdr = fh.read(16)
            if len(hdr) < 8:
                return False
            n = int.from_bytes(hdr[:4], "big")
            kind = hdr[4:8]
            if n == 1:
                n = int.from_bytes(hdr[8:16], "big")
            if kind == b"moov":
                return True
            if kind == b"mdat":
                return False
            if n <= 0:
                return False
            pos += n
    return False


def audio_offset(mp4_audio: np.ndarray, wav: np.ndarray, sr: int, max_lag_ms: float = 120.0) -> tuple[float, float]:
    """Lag (ms) of the MP4 audio relative to the WAV (positive = MP4 audio late) and the
    normalised correlation peak, measured on the first 12 s."""
    n = min(len(mp4_audio), len(wav), int(12 * sr))
    a = mp4_audio[:n].mean(axis=1)
    b = wav[:n].mean(axis=1)
    m = int(max_lag_ms / 1000 * sr)
    size = 1 << int(math.ceil(math.log2(2 * n)))
    xc = np.fft.irfft(np.fft.rfft(a, size) * np.conj(np.fft.rfft(b, size)), size)
    xc = np.concatenate([xc[-m:], xc[: m + 1]])
    k = int(np.argmax(xc))
    lag = k - m
    peak = xc[k] / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)
    return lag / sr * 1000.0, float(peak)


def check_audio(mp4: Path, wav_path: Path) -> tuple[list[dict], float]:
    import soundfile as sf
    from ..audio.effects import loudness_lufs, true_peak_db
    wav, sr = sf.read(str(wav_path), always_2d=True)
    a = decode_audio(mp4, sr)
    lag_ms, peak = audio_offset(a, wav, sr)
    res = [_check("audio_match.offset", "MP4 audio offset vs. approved WAV", "PASS" if abs(lag_ms) <= 2.0 else ("WARNING" if abs(lag_ms) <= 20 else "FAIL"),
                  round(lag_ms, 3), "|offset| ≤ 2 ms", "cross-correlation, first 12 s"),
           _check("audio_match.similarity", "MP4 audio is the approved reconstruction", "PASS" if peak > 0.98 else ("WARNING" if peak > 0.9 else "FAIL"),
                  round(peak, 4), "> 0.98 normalised correlation")]
    lufs = loudness_lufs(a, sr)
    tp = true_peak_db(a)
    res.append(_check("audio_master.loudness", "Integrated loudness after AAC", "PASS" if abs(lufs + 14) <= 1 else "WARNING", round(lufs, 2), "-14 ± 1 LUFS"))
    res.append(_check("audio_master.true_peak", "True peak after AAC", "PASS" if tp <= -1.0 else ("WARNING" if tp <= -0.1 else "FAIL"), round(tp, 2), "≤ -1.0 dBTP",
                      "AAC encoding can raise inter-sample peaks above the WAV master"))
    return res, lag_ms


def playhead_strip(manifest: dict) -> tuple[int, int, int, int]:
    """Crop (w, h, x, y) around the playhead column in output pixels."""
    s = manifest["safeZone"]
    left, width = s["left"], REF_W - s["left"] - s["right"]
    cx = left + 0.4 * width
    k = manifest["width"] / REF_W
    w = int(round(56 * k)) // 2 * 2
    x = int(round((cx - 28) * k))
    y = int(round(560 * k))
    h = int(round(860 * k)) // 2 * 2
    return w, h, x, y


# Layouts that show the small chord label below the hook text (chordScale 0.5 in
# visual/src/engine/layout.ts; tests/test_qa_regions.py keeps the two in step). All other
# layouts show the big label high up.
SMALL_LABEL_LAYOUTS = {"hook", "quiz"}


def label_region_for(manifest: dict, t: float) -> int:
    """Index into label_regions() where the chord label is drawn on the frame of a change at t.
    A layout morph starting at t has progress 0 on that frame, so the layout of the scene
    *before* t decides. Using only that region keeps fading hook/question text (which sits in
    the big-label region) from being mistaken for the label switch."""
    layout = manifest["scenes"][0]["layout"]
    for sc in manifest["scenes"]:
        if sc["start"] < t - 1e-6:
            layout = sc["layout"]
    return 1 if layout in SMALL_LABEL_LAYOUTS else 0


def label_regions(manifest: dict) -> list[tuple[int, int, int, int]]:
    """Crops (w, h, x, y) for the chord label in its two layout positions (big label high up,
    small label below the hook text), excluding the countdown ring on the right."""
    s = manifest["safeZone"]
    k = manifest["width"] / REF_W
    x0, x1 = s["left"] + 40, REF_W - s["right"] - 140
    out = []
    for y0, y1 in ((290, 530), (530, 640)):
        w = int(round((x1 - x0) * k)) // 2 * 2
        h = int(round((y1 - y0) * k)) // 2 * 2
        out.append((w, h, int(round(x0 * k)), int(round(y0 * k))))
    return out


def layout_morphs(manifest: dict) -> list[float]:
    """Scene starts where the layout changes (the stage moves for MORPH_SEC = 0.6 s)."""
    sc = manifest["scenes"]
    return [sc[i]["start"] for i in range(1, len(sc)) if sc[i]["layout"] != sc[i - 1]["layout"]]


def _frame_diffs(frames: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mean and max absolute difference between consecutive frames (index i = frame i vs i-1;
    index 0 = 0). Computed in chunks to keep memory low."""
    n = len(frames)
    mean, mx = np.zeros(n), np.zeros(n)
    for a in range(1, n, 256):
        b = min(n, a + 256)
        d = np.abs(frames[a:b].astype(np.int16) - frames[a - 1:b - 1].astype(np.int16))
        mean[a:b] = d.mean(axis=(1, 2))
        mx[a:b] = d.max(axis=(1, 2))
    return mean, mx


def _peak_rows(manifest: dict, signals: list[np.ndarray], *, window: float = 0.25, floor: float = 0.25,
               region_for=None) -> list[dict]:
    """Per chord change: the frame of the largest change inside ±window, taken from the signal
    with the highest contrast (peak / median of the rest of the window). With region_for(t),
    only that signal is used."""
    fps = manifest["fps"]
    morphs = layout_morphs(manifest)
    rows, prev = [], None
    for c in manifest["music"]["chords"]:
        sym = c["symbol"]
        if c["start"] <= 1e-6 or sym == prev:
            prev = sym
            continue  # frame 0 has no previous frame; identical neighbours show no change
        prev = sym
        exp = first_frame_at_or_after(c["start"], fps)
        best = None
        allowed = [region_for(c["start"])] if region_for else range(len(signals))
        for si in allowed:
            signal = signals[si]
            lo, hi = max(1, exp - int(window * fps)), min(len(signal) - 1, exp + int(window * fps))
            seg = signal[lo:hi + 1]
            f = lo + int(np.argmax(seg))
            others = np.delete(seg, f - lo)
            # floor in the denominator: a static region (median ~0) must not turn noise into contrast
            contrast = float(signal[f] / (np.median(others) + floor)) if len(others) else 0.0
            if best is None or contrast > best[1]:
                best = (f, contrast, si, float(signal[f]))
        f, contrast, si, peak = best
        morph = any(abs(c["start"] - m) < 0.7 for m in morphs)
        rows.append({"chord": sym, "start": c["start"], "expectedFrame": exp, "measuredFrame": f,
                     "errorFrames": f - exp, "quantisationMs": round((exp / fps - c["start"]) * 1000, 2),
                     "peak": round(peak, 3), "contrast": round(contrast, 1), "region": si, "layoutMorph": morph})
    return rows


def check_av_sync(mp4: Path, manifest: dict, audio_lag_ms: float) -> tuple[list[dict], dict]:
    """Two independent video measurements per chord change, each compared with the expected
    frame (first frame whose time >= chord start):

    * label   – largest frame-to-frame change in the chord-label region (the label swaps
                exactly at the chord start);
    * onset   – largest brightness increase in the playhead column (bass re-strike / moving
                voices flash at the onset).

    The audio offset of the MP4 relative to the approved WAV is measured separately; the WAV
    itself is rendered sample-accurately from the same note times (sample = round(t * sr))."""
    fps = manifest["fps"]
    lab_signals = []
    for crop in label_regions(manifest):
        frames = decode_gray(mp4, crop=crop, scale=(240, max(2, int(round(240 * crop[1] / crop[0])))))
        lab_signals.append(_frame_diffs(frames)[0])
    w, h, x, y = playhead_strip(manifest)
    strip = decode_gray(mp4, crop=(w, h, x, y), scale=(28, 430)).astype(np.int16)
    pos = np.zeros(len(strip))
    pos[1:] = np.clip(strip[1:] - strip[:-1], 0, None).sum(axis=(1, 2)) / (28 * 430)
    label_rows = _peak_rows(manifest, lab_signals, region_for=lambda t: label_region_for(manifest, t))
    for r in label_rows:
        # the morph carries the label from one region to the other: its motion swamps the switch
        r["labelMoves"] = label_region_for(manifest, r["start"]) != label_region_for(manifest, r["start"] + 0.7)
    onset_rows = _peak_rows(manifest, [pos], floor=0.05)
    if not label_rows:
        return [_check("av_sync", "A/V sync", "NOT TESTED", detail="no chord changes")], {}
    frame_ms = 1000.0 / fps

    def summary(rows: list[dict], min_contrast: float, skip_morph: bool) -> tuple[list[int], int]:
        ok = [r["errorFrames"] for r in rows if r["contrast"] >= min_contrast and not (skip_morph and r["layoutMorph"])
              and not r.get("labelMoves")]
        return ok, len(rows) - len(ok)

    lab_err, lab_skip = summary(label_rows, 3.0, False)
    on_err, on_skip = summary(onset_rows, 2.0, True)
    res = []
    if lab_err:
        mx = max(abs(e) for e in lab_err)
        res.append(_check("av_sync.label_frames", "Chord label switch frame vs. expected frame",
                          "PASS" if mx == 0 else ("WARNING" if mx <= 1 else "FAIL"),
                          {"measured": len(lab_err), "exact": sum(1 for e in lab_err if e == 0), "maxErrorFrames": mx},
                          "0 frames", f"{lab_skip} changes not measurable (label moves with a layout morph, is hidden, or changes too little); "
                          "the label logic itself is unit-tested (visual/tests/time.test.ts)"))
    else:
        res.append(_check("av_sync.label_frames", "Chord label switch frame vs. expected frame", "NOT TESTED",
                          detail="no measurable label change"))
    if on_err:
        mx = max(abs(e) for e in on_err)
        res.append(_check("av_sync.onset_frames", "Note-onset flash at playhead vs. expected frame",
                          "PASS" if mx <= 1 else ("WARNING" if mx <= 2 else "FAIL"),
                          {"measured": len(on_err), "exact": sum(1 for e in on_err if e == 0), "maxErrorFrames": mx},
                          "≤ 1 frame (dot snap animation spans several frames)",
                          f"{on_skip} changes excluded: within 0.7 s of a layout morph (stage moves) or too little contrast"))
    measured = [r for r in label_rows if r["contrast"] >= 3.0 and not r["labelMoves"]]
    worst_video = max((r["quantisationMs"] + r["errorFrames"] * frame_ms for r in measured), key=abs, default=float("nan"))
    combined = abs(worst_video) + abs(audio_lag_ms) if not math.isnan(worst_video) else float("nan")
    st = "NOT TESTED" if math.isnan(combined) else ("PASS" if combined <= frame_ms + 2.0 else ("WARNING" if combined <= 45.0 else "FAIL"))
    res.append(_check("av_sync.combined", "Worst-case A/V offset (frame quantisation + label error + MP4 audio offset)", st,
                      None if math.isnan(combined) else round(combined, 2),
                      f"≤ 1 frame ({frame_ms:.1f} ms) + 2 ms; WARNING ≤ 45 ms",
                      "visuals appear on the first frame at or after the audio event (≤ 1 frame late by design); 45 ms = audio-lead detectability in ITU-R BT.1359"))
    return res, {"label": label_rows, "onset": onset_rows}


def check_frames(mp4: Path, manifest: dict, label_rows: list[dict]) -> list[dict]:
    """Black frames, frozen stretches and the loop seam from one low-resolution decode."""
    fps = manifest["fps"]
    small = decode_gray(mp4, scale=(180, 320))
    mean, mx = _frame_diffs(small)
    content = (small > 70).mean(axis=(1, 2))
    empty = np.where(content < 0.0005)[0]
    res = [_check("black_frames", "Visually empty frames (all frames)", "PASS" if len(empty) == 0 else "FAIL",
                  int(len(empty)), "0", f"min content ratio {content.min():.4f}" + (f"; first at {empty[0] / fps:.2f} s" if len(empty) else ""))]
    still = mx[1:] < 3  # no pixel changed by more than 3 levels
    runs, cur = [], 0
    for i, s_ in enumerate(still):
        cur = cur + 1 if s_ else 0
        if cur == int(fps):
            runs.append(round((i + 2 - cur) / fps, 2))
    res.append(_check("frozen_frames", "Frozen video ≥ 1 s (no pixel changes > 3 levels)", "PASS" if not runs else "WARNING",
                      len(runs), "0", ", ".join(map(str, runs[:5])) or "the stage scrolls continuously"))
    if not manifest.get("loop"):
        res.append(_check("loop_seam", "Loop seam", "NOT TESTED", detail="episode is not a loop"))
        return res
    seam = float(np.abs(small[0].astype(np.int16) - small[-1].astype(np.int16)).mean())
    change_frames = [r["expectedFrame"] for r in label_rows]
    ref = float(np.median(mean[change_frames])) if change_frames else float(np.percentile(mean[1:], 95))
    first_chord = manifest["music"]["chords"][0]["symbol"]
    last_chord = manifest["music"]["chords"][-1]["symbol"]
    is_change = first_chord != last_chord
    st = "PASS" if seam <= 1.5 * ref else ("WARNING" if seam <= 3 * ref else "FAIL")
    res.append(_check("loop_seam", "Last → first frame difference", st, round(seam, 3),
                      f"≤ 1.5 × median difference at chord changes ({ref:.3f})",
                      f"the seam is a chord change ({last_chord} → {first_chord})" if is_change else "same chord across the seam"))
    return res


def check_safe_zone(mp4: Path, manifest: dict) -> list[dict]:
    """Heuristic: bright pixels (text-like) inside the platform UI bands. The voice lines are
    allowed to run through the side margin (time axis), so only the top and bottom bands and
    the right margin outside the stage are measured."""
    s = manifest["safeZone"]
    k = 540 / REF_W
    small = decode_gray(mp4, scale=(540, 960), fps=1)
    top = small[:, : int(s["top"] * k), :]
    if manifest.get("internalTest"):
        # internal-test marker sits at safe.top - 56 .. safe.top - 20 on purpose; never published
        y0, y1 = int((s["top"] - 64) * k), int((s["top"] - 8) * k)
        top = np.concatenate([top[:, :y0, :], top[:, y1:, :]], axis=1)
    bottom = small[:, int((REF_H - s["bottom"]) * k):, :]
    tb = float((top > 110).mean(axis=(1, 2)).max())
    bb = float((bottom > 110).mean(axis=(1, 2)).max())
    res = [_check("safe_zone.bottom", "Bright content in bottom UI band", "PASS" if bb < 0.002 else "WARNING", round(bb, 5), "< 0.2 % of band pixels",
                  "heuristic, not a platform preview"),
           _check("safe_zone.top", "Bright content in top UI band", "PASS" if tb < 0.002 else "WARNING", round(tb, 5), "< 0.2 % of band pixels",
                  "internal-test marker rows excluded (never published)" if manifest.get("internalTest") else "heuristic")]
    return res


# --------------------------------------------------------------------------- contact sheets

def _font(size: int):
    from PIL import ImageFont
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def extract_frames(mp4: Path, frames: list[int], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("f_*.png"):
        old.unlink()
    frames = sorted(set(frames))
    sel = "+".join(f"eq(n\\,{f})" for f in frames)
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", f"select='{sel}'", "-vsync", "0",
                    str(out_dir / "tmp_%04d.png")], check=True)
    paths = []
    for i, f in enumerate(frames):
        src = out_dir / f"tmp_{i + 1:04d}.png"
        dst = out_dir / f"f_{f:05d}.png"
        if src.exists():
            src.rename(dst)
            paths.append(dst)
    return paths


def contact_sheet(paths: list[Path], labels: list[str], out: Path, cols: int = 6, tile_w: int = 270) -> Path:
    from PIL import Image, ImageDraw
    tiles = [Image.open(p).convert("RGB") for p in paths]
    if not tiles:
        raise ValueError("no frames")
    th = int(tile_w * tiles[0].height / tiles[0].width)
    rows = int(math.ceil(len(tiles) / cols))
    pad = 28
    sheet = Image.new("RGB", (cols * tile_w, rows * (th + pad)), (18, 18, 20))
    draw = ImageDraw.Draw(sheet)
    font = _font(15)
    for i, (im, lab) in enumerate(zip(tiles, labels)):
        x, y = (i % cols) * tile_w, (i // cols) * (th + pad)
        sheet.paste(im.resize((tile_w, th)), (x, y + pad))
        draw.text((x + 6, y + 6), lab, fill=(230, 230, 230), font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out


def review_frames(manifest: dict) -> list[tuple[int, str]]:
    fps, n = manifest["fps"], manifest["durationInFrames"]
    picks: dict[int, str] = {}
    for c in manifest["music"]["chords"]:
        f = min(n - 1, first_frame_at_or_after(c["start"], fps) + max(1, fps // 10))
        picks.setdefault(f, f"{c['start']:.2f}s {c['symbol']}")
    for sc in manifest["scenes"]:
        f = min(n - 1, int(math.ceil((sc["start"] + 0.7) * fps)))
        picks[f] = f"{sc['start']:.2f}s +0.7 [{sc['type']}]"
    t = 0.0
    while t < manifest["durationSec"]:
        f = int(round(t * fps))
        picks.setdefault(f, f"{t:.1f}s")
        t += 5.0
    picks[n - 1] = f"last frame {n - 1}"
    return sorted(picks.items())


# --------------------------------------------------------------------------- driver

def run_qa(ep_dir: str | Path, preset: str = "preview", *, sheets: bool = True) -> dict:
    ep = Path(ep_dir).resolve()
    episode = read_json(ep / "episode.json")
    info_path = ep / "build" / f"render-info.{preset}.json"
    if not info_path.exists():
        raise FileNotFoundError(f"{info_path} missing: render first")
    rinfo = read_json(info_path)
    mp4 = ROOT / rinfo["output"]
    manifest = read_json(ROOT / rinfo["manifest"])
    wav = ep / "build" / "audio" / "reconstruction.wav"
    import soundfile as sf
    wav_sec = sf.info(str(wav)).duration
    out_dir = ep / "qa" / preset
    checks: list[dict] = []
    checks += check_container(probe(mp4), manifest, wav_sec)
    checks += check_integrity(mp4)
    checks += check_music_and_quiz(ep, rinfo, manifest)
    audio_checks, lag = check_audio(mp4, wav)
    checks += audio_checks
    sync_checks, sync_rows = check_av_sync(mp4, manifest, lag)
    checks += sync_checks
    checks += check_frames(mp4, manifest, sync_rows.get("label", []))
    checks += check_safe_zone(mp4, manifest)
    meta_path = ep / "build" / "audio" / "audio-meta.json"
    if meta_path.exists():
        aq = read_json(meta_path).get("qa", {})
        for key, val in aq.items():
            if isinstance(val, dict) and "status" in val:
                measured = {k: v for k, v in val.items() if k not in ("status", "method") and not isinstance(v, (dict, list))}
                note = val.get("method", "")
                if key == "loopSeam":
                    measured = {"seamLevelDeltaDb": val["seam"]["levelDeltaDb"], "seamMaxStep": val["seam"]["maxSampleStep"]}
                    if val.get("interior"):
                        measured.update({"interiorRange": val["interior"]["levelDeltaDbRange"], "interiorMaxStep": val["interior"]["maxSampleStepMax"]})
                    note = val.get("rule", "")
                if key == "phoneSpeaker":
                    measured = {"bassDeficitDb": val.get("bassDeficitDb"), "threshold": val.get("threshold")}
                    note = val.get("method", "")
                if key == "frequencyBalance":
                    measured = val["energyShare"]
                checks.append(_check(f"audio_wav.{key}", f"WAV master: {key}", val["status"], measured, None, note))
        am = read_json(meta_path)
        vo = am.get("vocalOverlay")
        for L in (am.get("originalLayers") or {}).get("layers", []):
            checks.append(_check("rights.original_audio", "Video audio contains original recorded audio",
                                 "WARNING", f"{L['id']} (stems {', '.join(L['stems'])}) {L['from']:.2f}–{L['to']:.2f} s", "none",
                                 "owner decision recorded in episode.json originalLayers; use NOT cleared "
                                 "(Content ID: mute / block / revenue to the rights holder possible)"))
        if vo:
            checks.append(_check("rights.original_audio", "Video audio contains original recorded audio",
                                 "WARNING", f"{vo['type']} {vo['from']:.2f}–{vo['to']:.2f} s", "none",
                                 "owner decision recorded in episode.json vocalOverlay; use NOT cleared "
                                 "(Content ID: mute / block / revenue to the rights holder possible)"))
    sheet_paths = []
    if sheets:
        picks = review_frames(manifest)
        paths = extract_frames(mp4, [f for f, _ in picks], out_dir / "frames")
        by_f = {int(p.stem.split("_")[1]): p for p in paths}
        sel = [(by_f[f], lab) for f, lab in picks if f in by_f]
        for i in range(0, len(sel), 24):
            chunk = sel[i:i + 24]
            sp = contact_sheet([p for p, _ in chunk], [lab for _, lab in chunk], out_dir / f"contact_sheet_{i // 24 + 1}.png")
            sheet_paths.append(str(sp.relative_to(ROOT)))
        checks.append(_check("visual_review", "Human visual review of contact sheets and moving video", "NOT TESTED",
                             detail="automated checks cannot judge design quality; review the sheets and the MP4"))
    checks.append(_check("platform_preview", "Upload preview on TikTok / Reels / Shorts", "NOT TESTED", detail="requires the user's accounts"))
    checks.append(_check("device_playback", "Playback on a real phone", "NOT TESTED", detail="no device attached to this session"))
    worst = max((c["status"] for c in checks if c["status"] != "NOT TESTED"), key=lambda s: STATUS_ORDER[s], default="NOT TESTED")
    report = {"episode": episode["id"], "preset": preset, "video": rinfo["output"], "videoSha256": sha256_file(mp4),
              "render": rinfo, "overall": worst,
              "counts": {s: sum(1 for c in checks if c["status"] == s) for s in ("PASS", "WARNING", "FAIL", "NOT TESTED")},
              "checks": checks, "avSyncDetail": sync_rows, "contactSheets": sheet_paths}
    write_json(out_dir / "qa-report.json", report)
    (out_dir / "qa-report.md").write_text(report_markdown(report))
    return report


def report_markdown(r: dict) -> str:
    lines = [f"# QA report – {r['episode']} ({r['preset']})", "",
             f"Video: `{r['video']}`  ", f"SHA-256: `{r['videoSha256']}`  ",
             f"Render time: {r['render'].get('videoSeconds')} s video + {r['render'].get('muxSeconds')} s mux  ",
             f"**Overall (tested checks): {r['overall']}** – " + ", ".join(f"{k}: {v}" for k, v in r["counts"].items()), "",
             "| Check | Status | Measured | Threshold | Note |", "|---|---|---|---|---|"]
    for c in r["checks"]:
        val = c["value"] if not isinstance(c["value"], dict) else ", ".join(f"{k}={v}" for k, v in c["value"].items())
        lines.append(f"| {c['name']} | {c['status']} | {'' if val is None else val} | {c['threshold'] or ''} | {c['detail']} |")
    if r["avSyncDetail"]:
        lines += ["", "## A/V sync per chord change", "",
                  "Expected frame = first frame with t ≥ chord start (quantisation = how much later that frame is than the event).",
                  "Contrast = peak / median of the ±0.25 s window. Morph = a layout change moves the stage at this moment.", "",
                  "| t (s) | Chord | Expected | Quant. ms | Label frame | Label error | Label contrast | Onset frame | Onset error | Onset contrast | Morph |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        onsets = {o["expectedFrame"]: o for o in r["avSyncDetail"].get("onset", [])}
        for row in r["avSyncDetail"].get("label", []):
            o = onsets.get(row["expectedFrame"], {})
            lines.append(f"| {row['start']:.3f} | {row['chord']} | {row['expectedFrame']} | {row['quantisationMs']} | {row['measuredFrame']} | {row['errorFrames']} | "
                         f"{row['contrast']} | {o.get('measuredFrame', '')} | {o.get('errorFrames', '')} | {o.get('contrast', '')} | {('yes, label moves (not measurable)' if row.get('labelMoves') else 'yes') if row['layoutMorph'] else ''} |")
    if r["contactSheets"]:
        lines += ["", "## Contact sheets", ""] + [f"- `{p}`" for p in r["contactSheets"]]
    return "\n".join(lines) + "\n"
