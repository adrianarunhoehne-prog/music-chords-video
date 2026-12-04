"""Owner-facing chord chart (PNG, phone portrait): one cell per bar with the song time, the chord(s)
and a colour for how each chord is backed. Labels are German because the chart is for the owner's
approval, not for publication."""
from __future__ import annotations

from pathlib import Path

STATUS_COLOURS = {"verified": "#2E7D5B", "approved": "#8A6D1F", "review": "#2F5D8A", "none": "#1A1A1D"}
LEGEND = [("verified", "Zwei Quellen stimmen überein (bestätigt)"),
          ("approved", "Von dir entschieden (App bzw. deine Angabe)"),
          ("review", "Tutorial/Hooktheory – braucht dein OK"),
          ("none", "kein Akkord (Pause / Stopp)")]


def _kind(status: str) -> str:
    return {"verified": "verified", "approved": "approved"}.get(status, "review")


def chord_chart(music: dict, out: Path, *, song_start: float, title: str, bar_labels: dict | None = None,
                key_text: str = "") -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    bpm = music["tempo"]["bpm"]
    bar = 240.0 / bpm
    off = music["tempo"].get("offsetSec", 0.0)
    dur = music["timebase"]["durationSec"]
    nbars = int(round((dur - off) / bar + 0.49))
    # every chord sounding in a bar is listed, also when it started in an earlier bar (like a
    # chord chart); an uncovered rest of the bar (stop) is shown as "–"
    bars: dict[int, list] = {k: [] for k in range(1, nbars + 1)}
    for k in range(1, nbars + 1):
        a, b = off + (k - 1) * bar, min(off + k * bar, dur)
        covered = 0.0
        last_end = a
        for c in music["chords"]:
            ov = min(b, c["end"]) - max(a, c["start"])
            if ov > 0.05:
                if c["start"] > last_end + 0.3 * bar / 4 and bars[k]:
                    bars[k].append(("–", "none", None))
                other = next((s.get("otherReference") for s in c.get("sources", []) if s.get("otherReference")), None)
                bars[k].append((c.get("display", c["symbol"]), _kind(c["verification"]["status"]), other))
                covered += ov
                last_end = min(b, c["end"])
        if bars[k] and b - last_end > 0.3 * bar / 4:
            bars[k].append(("–", "none", None))
    rows = (nbars + 3) // 4
    fig, ax = plt.subplots(figsize=(7.2, 1.4 + rows * 0.95 + 1.3), dpi=200)
    fig.patch.set_facecolor("#000")
    ax.set_facecolor("#000")
    ax.set_xlim(0, 4)
    ax.set_ylim(rows + 1.5, -1.4)
    ax.axis("off")
    ax.text(0, -1.0, title, color="#F5F5F7", fontsize=15, weight="bold")
    ax.text(0, -0.55, f"{bpm:g} BPM · {key_text} · {nbars} Takte = {dur:.1f} s · Zeit = Stelle im Original".replace(".", ","),
            color="#AAA", fontsize=9.5)
    labels = {int(k): v for k, v in (bar_labels or {}).items()}
    from .arrangement import bar_sources
    srcs = {b["bar"]: b for b in bar_sources(music)}      # original song time (and bar) of each bar
    # an arranged loop (bar plan with labels): its section labels, above the section's first bar
    sec_labels = {int(round((s["start"] - off) / bar)) + 1: s["label"] for s in music.get("sections") or []
                  if "sourceStart" in s and s.get("label") and len(music["sections"]) > 1}
    for k in range(1, nbars + 1):
        r, col = divmod(k - 1, 4)
        x, y = col, r + 0.1
        items = bars[k]
        kinds = {i[1] for i in items if i[1] != "none"}
        kind = "none" if not kinds else ("review" if "review" in kinds else "approved" if "approved" in kinds else "verified")
        ax.add_patch(FancyBboxPatch((x + 0.04, y + 0.06), 0.92, 0.8, boxstyle="round,pad=0,rounding_size=0.06",
                                    fc=STATUS_COLOURS[kind], ec="none"))
        src = srcs.get(k, {"sourceStart": off + (k - 1) * bar, "sourceBar": None})
        mm, ss = divmod(song_start + src["sourceStart"], 60)
        ax.text(x + 0.1, y + 0.22, f"{k} · {int(mm)}:{ss:04.1f}", color="#DDD", fontsize=7.2)
        label = " → ".join(i[0] for i in items) if items else "–  (Pause)"
        ax.text(x + 0.1, y + 0.56, label, color="#FFF", fontsize=13 if len(label) < 8 else 10.5 if len(label) < 14 else 8.5,
                weight="bold")
        diff = [f"App: {', '.join(i[2])}" for i in items if i[2] and i[1] == "review"]
        if diff:
            ax.text(x + 0.1, y + 0.78, diff[0], color="#BFD7F0", fontsize=6.6)
        if k in sec_labels:
            ax.text(x + 0.06, y + 0.0, sec_labels[k], color="#FFD27A", fontsize=7.6, weight="bold")
        lab = None if sec_labels else labels.get(src["sourceBar"] if src["sourceBar"] is not None else k)
        if lab:
            ax.text(x + 0.92, y + 0.22, lab, color="#FFD27A", fontsize=6.8, ha="right")
    for i, (kind, text) in enumerate(LEGEND):
        yy = rows + 0.35 + i * 0.3
        ax.add_patch(FancyBboxPatch((0.06, yy - 0.1), 0.2, 0.2, boxstyle="round,pad=0,rounding_size=0.04",
                                    fc=STATUS_COLOURS[kind], ec="#555", lw=0.5))
        ax.text(0.36, yy, text, color="#CCC", fontsize=8, va="center")
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor="#000", bbox_inches="tight")
    plt.close(fig)
    return out


def german_key(tonic: str, mode: str) -> str:
    """'G#', 'minor' -> 'G♯-Moll'; 'B', 'major' -> 'H-Dur' (German B is B♭)."""
    name = "H" if tonic == "B" else tonic
    name = name.replace("#", "♯").replace("b", "♭") if len(name) > 1 else name
    return f"{name}-{'Moll' if mode == 'minor' else 'Dur'}"
