"""Musical data model: loading, schema validation, semantic checks, revisions, hashing.

Every production step reads the same approved music.json. The SHA-256 of that file is
recorded at analysis approval; renders check it so audio and animation can never be
built from different, unapproved data.
"""
from __future__ import annotations

import copy
import datetime as _dt
import hashlib
import json
from pathlib import Path

import jsonschema

from ..paths import SCHEMA_DIR
from ..theory import parse_chord, parse_note

SCHEMA_VERSION = "1.0.0"
_SCHEMAS: dict[str, dict] = {}


def load_schema(name: str) -> dict:
    if name not in _SCHEMAS:
        _SCHEMAS[name] = json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text())
    return _SCHEMAS[name]


def read_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text())


def canonical_bytes(data: dict) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False, sort_keys=False) + "\n").encode()


def write_json(path: str | Path, data: dict) -> str:
    """Write JSON deterministically and return its SHA-256."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    b = canonical_bytes(data)
    p.write_bytes(b)
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class ValidationError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


def schema_errors(data: dict, schema_name: str) -> list[str]:
    validator = jsonschema.Draft202012Validator(load_schema(schema_name))
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}"
            for e in sorted(validator.iter_errors(data), key=lambda e: list(map(str, e.path)))]


def semantic_errors(music: dict, *, eps: float = 1e-6) -> tuple[list[str], list[str]]:
    """Checks the schema cannot express. Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    dur = music["timebase"]["durationSec"]
    voice_ids = {v["id"] for v in music["voices"]}
    if len(voice_ids) != len(music["voices"]):
        errors.append("voices: duplicate voice id")

    prev_end = 0.0
    chord_ids = set()
    for i, c in enumerate(music["chords"]):
        where = f"chords[{i}] ({c.get('symbol')})"
        if c["id"] in chord_ids:
            errors.append(f"{where}: duplicate id {c['id']}")
        chord_ids.add(c["id"])
        if c["end"] <= c["start"]:
            errors.append(f"{where}: end <= start")
        if c["start"] < prev_end - eps:
            errors.append(f"{where}: overlaps previous chord")
        if c["end"] > dur + eps:
            errors.append(f"{where}: ends after durationSec")
        prev_end = c["end"]
        try:
            ch = parse_chord(c["symbol"])
        except ValueError as exc:
            errors.append(f"{where}: {exc}")
            continue
        if sorted(ch.pitch_classes) != sorted(c["pitchClasses"]):
            errors.append(f"{where}: pitchClasses {c['pitchClasses']} do not match symbol {ch.pitch_classes}")
        if ch.bass_spelling.ascii != c["bass"]:
            errors.append(f"{where}: bass {c['bass']} does not match symbol bass {ch.bass_spelling.ascii}")
        voicing = c.get("voicing", [])
        for v in voicing:
            if v["voiceId"] not in voice_ids:
                errors.append(f"{where}: voicing uses unknown voice {v['voiceId']}")
            if parse_note(v["name"]) != v["midi"]:
                errors.append(f"{where}: note name {v['name']} != MIDI {v['midi']}")
            if v["midi"] % 12 not in ch.pitch_classes and c["classification"] != "reimagined_harmony":
                errors.append(f"{where}: voicing note {v['name']} is not a chord tone of {c['symbol']}")
        if voicing:
            lowest = min(voicing, key=lambda v: v["midi"])
            if lowest["midi"] % 12 != ch.bass_pc:
                errors.append(f"{where}: lowest voicing note {lowest['name']} is not the bass {ch.bass_spelling.ascii}")
            if len({v["voiceId"] for v in voicing}) != len(voicing):
                errors.append(f"{where}: a voice appears twice in one voicing")
            missing = set(ch.required_pcs) - {v["midi"] % 12 for v in voicing}
            if missing:
                warnings.append(f"{where}: voicing omits required chord tone pitch classes {sorted(missing)}")
        if c["classification"] in ("unverified_hypothesis",) and c["verification"]["status"] == "approved":
            errors.append(f"{where}: an unverified hypothesis cannot be approved")

    by_voice: dict[str, list[dict]] = {}
    for i, n in enumerate(music["noteEvents"]):
        where = f"noteEvents[{i}]"
        if n["voiceId"] not in voice_ids:
            errors.append(f"{where}: unknown voice {n['voiceId']}")
        if n["end"] <= n["start"]:
            errors.append(f"{where}: end <= start")
        if n["end"] > dur + eps:
            errors.append(f"{where}: ends after durationSec")
        if parse_note(n["name"]) != n["midi"]:
            errors.append(f"{where}: note name {n['name']} != MIDI {n['midi']}")
        if n.get("chordId") and n["chordId"] not in chord_ids:
            errors.append(f"{where}: unknown chord {n['chordId']}")
        by_voice.setdefault(n["voiceId"], []).append(n)
    for vid, notes in by_voice.items():
        notes = sorted(notes, key=lambda n: n["start"])
        for a, b in zip(notes, notes[1:]):
            if b["start"] < a["end"] - eps:
                errors.append(f"voice {vid}: overlapping notes {a['id']} and {b['id']} (one voice = one note at a time)")
    return errors, warnings


def validate_music(music: dict) -> list[str]:
    """Raise ValidationError on schema or semantic errors; return warnings."""
    errs = schema_errors(music, "music-data")
    if errs:
        raise ValidationError(errs)
    errs, warns = semantic_errors(music)
    if errs:
        raise ValidationError(errs)
    return warns


def bump_revision(music: dict, change: str, author: str = "claude") -> dict:
    out = copy.deepcopy(music)
    out["revision"] = int(out.get("revision", 0)) + 1
    out.setdefault("history", []).append({
        "revision": out["revision"],
        "date": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "author": author,
        "change": change,
    })
    return out


MIGRATIONS: dict[str, callable] = {}
"""schemaVersion -> function(dict) -> dict upgrading to the next version.
Empty while 1.0.0 is the only version; add an entry whenever the schema changes."""


def migrate(music: dict) -> dict:
    version = music.get("schemaVersion")
    guard = 0
    while version != SCHEMA_VERSION:
        if version not in MIGRATIONS:
            raise ValidationError([f"no migration from schemaVersion {version!r} to {SCHEMA_VERSION}"])
        music = MIGRATIONS[version](music)
        version = music["schemaVersion"]
        guard += 1
        if guard > 20:
            raise RuntimeError("migration loop")
    return music
