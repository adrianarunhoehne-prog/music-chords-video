"""Reference-video analysis tooling (PROJECT_SPEC §4).

Measures what can be measured objectively and prepares material for the frame-by-frame
human/Claude review that the Reference Analysis Report needs:

* container facts (ffprobe)
* frames every `interval` seconds + contact sheets
* scene cuts (ffmpeg scene score)
* global motion per frame pair by phase correlation: direction and speed of the dominant
  movement (e.g. "content scrolls right-to-left at 150 px/s" = time runs horizontally)
* brightness / colour statistics (share of near-black pixels, dominant hues)

Only the motion logic of a reference is used; its branding and exact design are not copied.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np

from .data import write_json
from .qa import contact_sheet, probe


def _decode(path: Path, w: int, h: int, fps: float | None = None, color: bool = False) -> np.ndarray:
    vf = ([f"fps={fps}"] if fps else []) + [f"scale={w}:{h}:flags=area", "format=rgb24" if color else "format=gray"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", ",".join(vf), "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    ch = 3 if color else 1
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, ch) if color else np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def phase_shift(a: np.ndarray, b: np.ndarray) -> tuple[float, float, float]:
    """(dx, dy, peak) such that b ≈ a shifted by (dx, dy) pixels; sub-pixel by parabolic fit."""
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    fa, fb = np.fft.fft2(a * win), np.fft.fft2(b * win)
    r = fb * np.conj(fa)
    r /= np.abs(r) + 1e-9
    c = np.fft.ifft2(r).real
    iy, ix = np.unravel_index(np.argmax(c), c.shape)

    def sub(arr, i, n):
        l, m, rr = arr[(i - 1) % n], arr[i], arr[(i + 1) % n]
        den = l - 2 * m + rr
        return i + (0.5 * (l - rr) / den if abs(den) > 1e-12 else 0.0)

    dy = sub(c[:, ix], iy, c.shape[0])
    dx = sub(c[iy, :], ix, c.shape[1])
    if dx > c.shape[1] / 2:
        dx -= c.shape[1]
    if dy > c.shape[0] / 2:
        dy -= c.shape[0]
    return float(dx), float(dy), float(c[iy, ix])


def block_motion(a: np.ndarray, b: np.ndarray, *, block: int = 12, max_dx: int = 8, max_dy: int = 4,
                 min_change: float = 3.0) -> list[tuple[int, int]]:
    """Per moving block: the (dx, dy) that best maps frame a onto frame b (SSD search).
    Only blocks that change between the frames and have texture are used, so a static
    overlay (playhead, labels) cannot pin the estimate to zero."""
    h, w = a.shape
    ys = range(max_dy, h - block - max_dy, block)
    xs = range(max_dx, w - block - max_dx, block)
    out = []
    for y in ys:
        for x in xs:
            pb = b[y:y + block, x:x + block]
            pa0 = a[y:y + block, x:x + block]
            if np.abs(pb - pa0).mean() < min_change or pb.std() < 4:
                continue
            errs = np.empty((2 * max_dy + 1, 2 * max_dx + 1))
            for iy, dy in enumerate(range(-max_dy, max_dy + 1)):
                for ix, dx in enumerate(range(-max_dx, max_dx + 1)):
                    pa = a[y - dy:y - dy + block, x - dx:x - dx + block]
                    errs[iy, ix] = np.sum((pa - pb) ** 2)
            iy, ix = np.unravel_index(np.argmin(errs), errs.shape)

            def sub(e3: np.ndarray) -> float:  # parabolic refinement around the minimum
                den = e3[0] - 2 * e3[1] + e3[2]
                return float(0.5 * (e3[0] - e3[2]) / den) if den > 1e-9 else 0.0

            fx = ix - max_dx + (sub(errs[iy, ix - 1:ix + 2]) if 0 < ix < errs.shape[1] - 1 else 0.0)
            fy = iy - max_dy + (sub(errs[iy - 1:iy + 2, ix]) if 0 < iy < errs.shape[0] - 1 else 0.0)
            out.append((fx, fy))
    return out


def motion_profile(path: Path, *, width: int = 270, fps: float = 15.0, band: tuple[float, float] = (0.2, 0.8),
                   step: int = 3) -> dict:
    """Dominant motion of moving content in the central band, in source pixels per second."""
    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    sw, sh = v["width"], v["height"]
    h = int(round(width * sh / sw)) // 2 * 2
    frames = _decode(path, width, h, fps=fps).astype(np.float64)
    y0, y1 = int(band[0] * h), int(band[1] * h)
    k = sw / width
    shifts = []
    for i in range(1, len(frames), step):
        shifts += block_motion(frames[i - 1, y0:y1], frames[i, y0:y1])
    if not shifts:
        return {"samples": 0, "direction": "no moving content found"}
    arr = np.array(shifts)
    pairs, counts = np.unique(np.round(arr), axis=0, return_counts=True)
    order = np.argsort(counts)[::-1]
    top = [{"dxPx": int(pairs[j][0]), "dyPx": int(pairs[j][1]), "share": round(float(counts[j] / counts.sum()), 3)} for j in order[:5]]
    moving = arr[(np.abs(arr[:, 0]) >= 0.5) | (np.abs(arr[:, 1]) >= 0.5)]
    dom = moving if len(moving) else arr
    vx = float(np.median(dom[:, 0])) * k * fps
    vy = float(np.median(dom[:, 1])) * k * fps
    direction = "static" if abs(vx) < 5 and abs(vy) < 5 else (
        ("content moves right→left (time runs left→right past a fixed playhead)" if vx < 0 else "content moves left→right")
        if abs(vx) >= abs(vy) else ("content moves upward" if vy < 0 else "content moves downward (falling)"))
    return {"movingBlocks": int(len(arr)), "dominantShifts": top, "medianVxPxPerSec": round(vx, 1),
            "medianVyPxPerSec": round(vy, 1), "direction": direction,
            "band": band, "analysisFps": fps, "sourceSize": [sw, sh],
            "note": "block matching with sub-pixel refinement; verify by looking at the frames"}


def scene_cuts(path: Path, threshold: float = 0.3) -> list[float]:
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-vf", f"select='gt(scene,{threshold})',showinfo",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    return [round(float(ln.split("pts_time:")[1].split()[0]), 3) for ln in out.splitlines() if "pts_time:" in ln]


def colour_stats(path: Path) -> dict:
    fr = _decode(path, 135, 240, fps=1, color=True).astype(np.float64) / 255.0
    lum = 0.2126 * fr[..., 0] + 0.7152 * fr[..., 1] + 0.0722 * fr[..., 2]
    mx, mn = fr.max(axis=-1), fr.min(axis=-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    rgb = fr[(sat > 0.35) & (mx > 0.35)]
    hues = []
    if len(rgb):
        r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
        h = (np.degrees(np.arctan2(math.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
        hist, edges = np.histogram(h, bins=12, range=(0, 360))
        hues = [{"hueDeg": int(edges[i]), "share": round(float(hist[i] / hist.sum()), 3)} for i in np.argsort(hist)[::-1][:4]]
    return {"nearBlackShare": round(float((lum < 0.06).mean()), 3), "meanLuma": round(float(lum.mean()), 3), "dominantHues": hues}


def analyze_reference(video: str | Path, out_dir: str | Path, *, interval: float = 0.5) -> dict:
    video, out = Path(video), Path(out_dir)
    (out / "frames").mkdir(parents=True, exist_ok=True)
    info = probe(video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    dur = float(info["format"]["duration"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"fps=1/{interval}",
                    str(out / "frames" / "t_%04d.png")], check=True)
    frames = sorted((out / "frames").glob("t_*.png"))
    sheets = []
    for i in range(0, len(frames), 24):
        chunk = frames[i:i + 24]
        labels = [f"{(i + j) * interval:.1f}s" for j in range(len(chunk))]
        sheets.append(str(contact_sheet(chunk, labels, out / f"contact_sheet_{i // 24 + 1}.png")))
    report = {"video": video.name, "durationSec": round(dur, 3), "size": [v["width"], v["height"]],
              "fps": v["r_frame_rate"], "codec": v["codec_name"],
              "sceneCuts": scene_cuts(video), "motion": motion_profile(video), "colour": colour_stats(video),
              "frameInterval": interval, "frames": len(frames), "contactSheets": sheets}
    write_json(out / "reference-measurements.json", report)
    return report


if __name__ == "__main__":  # pragma: no cover
    import sys
    print(json.dumps(analyze_reference(sys.argv[1], sys.argv[2]), indent=2))
