"""Repository paths (resolved from this file, independent of the working directory)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "schemas"
CONFIG_DIR = ROOT / "config"
EPISODES_DIR = ROOT / "episodes"
INPUT_DIR = ROOT / "input"
EXPORTS_DIR = ROOT / "exports"
LOGS_DIR = ROOT / "logs"
ASSETS_DIR = ROOT / "assets"
VISUAL_DIR = ROOT / "visual"
CACHE_DIR = ROOT / ".cache" / "lbe"

SOUNDFONT_CANDIDATES = [
    ASSETS_DIR / "soundfonts" / "FluidR3_GM.sf2",
    Path("/usr/share/sounds/sf2/FluidR3_GM.sf2"),
]


def soundfont_path() -> Path | None:
    for p in SOUNDFONT_CANDIDATES:
        if p.exists():
            return p
    return None
