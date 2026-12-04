"""Quiz validation (Formats A, C, D, E). Hard rules from PROJECT_SPEC.md §14-16."""
from __future__ import annotations

import re

BANNED_PATTERNS = [
    r"\bonly\s+\d+\s*%", r"\d+\s*%\s+(of people\s+)?(can|fail|get)", r"\bgenius\b", r"\bnobody can\b",
    r"\b(points?|score|scoring|leaderboard)\b", r"\btap\b", r"\bclick\b", r"\bcomment\s+your\s+score\b",
]


def validate_quiz(quiz: dict, *, fmt: str = "guess-the-song", music: dict | None = None,
                  reveal_window: tuple[float, float] = (10.0, 15.0)) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    opts = quiz.get("options", [])
    if quiz.get("answerMode", "options") == "comments":
        # viewers guess in the comments: nothing on screen may give the answer away
        if opts:
            errors.append("answer mode 'comments' shows no answer options")
        if quiz.get("revealAt") is not None:
            errors.append("answer mode 'comments' has no reveal")
        if not quiz.get("question", "").strip():
            errors.append("a question is required")
        for pat in BANNED_PATTERNS:
            if re.search(pat, quiz.get("question", ""), flags=re.I):
                errors.append(f"banned phrasing (invented statistic, scoring or fake interaction): /{pat}/")
        if quiz.get("scoring"):
            errors.append("scoring is not allowed")
        if fmt == "guess-the-song" and (quiz.get("melody") or (music is not None and any(
                {v["id"]: v["role"] for v in music["voices"]}.get(n["voiceId"]) == "melody" for n in music["noteEvents"]))):
            errors.append("guess-the-song audio must not contain the melody")
        if quiz.get("difficulty") not in ("easy", "medium", "hard"):
            errors.append("difficulty must be easy, medium or hard")
        return errors, warnings
    if not 2 <= len(opts) <= 4:
        errors.append(f"needs 2-4 answer options, has {len(opts)}")
    correct = [o for o in opts if o.get("correct")]
    if len(correct) != 1:
        errors.append(f"exactly one correct answer required, found {len(correct)}")
    texts = [o["text"].strip().lower() for o in opts]
    empty = sum(1 for t in texts if not t)
    if empty:
        errors.append(f"{empty} answer option(s) empty – fill in creative.json (phase 6)")
    filled = [t for t in texts if t]
    if len(set(filled)) != len(filled):
        errors.append("duplicate answer options")
    for o in opts:
        if len(o["text"]) > 34:
            warnings.append(f"answer '{o['text']}' is long for one line on mobile (>34 chars)")
        if not o["text"].isascii():
            warnings.append(f"answer '{o['text']}' contains non-ASCII characters: check spelling/rendering")
    all_text = " ".join([quiz.get("question", "")] + [o["text"] for o in opts])
    for pat in BANNED_PATTERNS:
        if re.search(pat, all_text, flags=re.I):
            errors.append(f"banned phrasing (invented statistic, scoring or fake interaction): /{pat}/")
    if quiz.get("scoring"):
        errors.append("scoring is not allowed")
    if fmt == "guess-the-song":
        if quiz.get("melody"):
            errors.append("guess-the-song audio must not contain the melody")
        ra = quiz.get("revealAt")
        if ra is None or not (reveal_window[0] <= ra <= reveal_window[1]):
            errors.append(f"reveal at {ra} s is outside the {reveal_window} s window")
        if music is not None:
            roles = {v["id"]: v["role"] for v in music["voices"]}
            if any(roles.get(n["voiceId"]) == "melody" for n in music["noteEvents"]):
                errors.append("music data contains melody notes; quiz audio would leak the melody")
    if quiz.get("difficulty") not in ("easy", "medium", "hard"):
        errors.append("difficulty must be easy, medium or hard")
    return errors, warnings
