from __future__ import annotations

import re
import unicodedata
from bisect import bisect_right
from dataclasses import dataclass
from math import floor, isfinite
from pathlib import Path

MOUTHS = ("aa", "ih", "ou", "ee", "oh", "rest")
_VOWELS = {
    "a": "aa",
    "ɑ": "aa",
    "ä": "aa",
    "i": "ih",
    "ɪ": "ih",
    "ɯ": "ou",
    "u": "ou",
    "ʊ": "ou",
    "e": "ee",
    "ɛ": "ee",
    "o": "oh",
    "ɔ": "oh",
}
_SILENCE = {"", "sil", "sp", "spn", "pau", "br", "breath", "<eps>", "<unk>"}
_CLOSED = {"p", "b", "m", "pp", "bb", "mm", "q", "cl", "ʔ"}
_TIER = re.compile(r"(?m)^\s*item \[\d+\]:\s*$")
_INTERVAL = re.compile(r"(?m)^\s*intervals \[\d+\]:\s*$")


@dataclass(frozen=True)
class Phone:
    start: float
    end: float
    label: str


def _field(block: str, field: str) -> str:
    match = re.search(rf"(?m)^\s*{field}\s*=\s*(.+?)\s*$", block)
    if match is None:
        raise ValueError(f"TextGrid interval or tier missing {field}")
    value = match.group(1)
    return value[1:-1].replace('""', '"') if value.startswith('"') and value.endswith('"') else value


def read_textgrid(path: str | Path, tier: str | None = None) -> tuple[list[Phone], float]:
    data = Path(path).read_bytes()
    encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    blocks = _TIER.split(data.decode(encoding))
    if len(blocks) < 2:
        raise ValueError("expected a long-format TextGrid")
    candidates = []
    for block in blocks[1:]:
        pieces = _INTERVAL.split(block)
        header = pieces[0]
        if _field(header, "class") != "IntervalTier":
            continue
        name = _field(header, "name")
        default = name.casefold() in {"phones", "phonemes"} or name.casefold().endswith(" - phones")
        if (tier is not None and name == tier) or (tier is None and default):
            candidates.append((name, pieces[1:]))
    if len(candidates) != 1:
        raise ValueError("expected one phone tier; specify --tier when the TextGrid has multiple speakers")
    phones = [
        Phone(float(_field(block, "xmin")), float(_field(block, "xmax")), _field(block, "text"))
        for block in candidates[0][1]
    ]
    return phones, float(_field(blocks[0], "xmax"))


def _label(text: str) -> str:
    word = unicodedata.normalize("NFKD", text.strip().casefold())
    return "".join(c for c in word if not unicodedata.combining(c) and c not in {"ː", "ˑ", "ˈ", "ˌ", ":"})


def _shape(label: str) -> str | None:
    if label in _SILENCE or label in _CLOSED:
        return "rest"
    if label in _VOWELS:
        return _VOWELS[label]
    if len(label) == 2 and label[0] == label[1]:
        return _VOWELS.get(label[0])
    if label.startswith("ɯ") or label.startswith("uᵝ"):
        return "ou"
    return None


def build_curves(phones: list[Phone], duration: float, *, fps: int = 60, transition: float = 0.065) -> dict:
    """Turn nonoverlapping phone intervals into normalized VRM mouth weights."""
    if not isfinite(duration) or duration <= 0 or type(fps) is not int or not 1 <= fps <= 240:
        raise ValueError("duration must be positive and fps an integer in [1, 240]")
    if not isfinite(transition) or not 0 <= transition <= 0.25:
        raise ValueError("transition must be in [0, 0.25] seconds")
    pieces = []
    cursor = 0.0
    for phone in sorted(phones, key=lambda x: x.start):
        if not isfinite(phone.start) or not isfinite(phone.end) or phone.start < cursor - 1e-8:
            raise ValueError("phone times must be finite and must not overlap")
        if phone.end <= phone.start or phone.end > duration + 1e-8:
            raise ValueError("phone must have positive length and fit in the audio")
        if phone.start > cursor:
            pieces.append((cursor, phone.start, "rest", True))
        label = _label(phone.label)
        hard = label in _CLOSED or label in _SILENCE
        pieces.append((max(cursor, phone.start), min(duration, phone.end), _shape(label), hard))
        cursor = phone.end
    if cursor < duration:
        pieces.append((cursor, duration, "rest", True))
    result = []
    for i, (start, end, mouth, hard) in enumerate(pieces):
        if mouth is None and end - start <= 0.08:
            left = pieces[i - 1][2] if i else None
            right = pieces[i + 1][2] if i + 1 < len(pieces) else None
            mouth = next((value for value in (right, left) if value and value != "rest"), None)
        target = mouth or "rest"
        if result and target == result[-1][2]:
            result[-1] = (result[-1][0], end, target, hard or result[-1][3])
        else:
            result.append((start, end, target, hard))

    changes = []
    for (left, at, prior, _), (_, right, next_mouth, hard) in zip(result, result[1:]):
        before = min((at - left) / 2, transition / 2)
        after = min((right - at) / 2, transition / 2)
        if prior == "rest":
            before = 0
        if next_mouth == "rest" and hard:
            after = 0
        changes.append((at - before, at + after, prior, next_mouth))
    starts = [change[0] for change in changes]
    first = result[0][2]
    times = [i / fps for i in range(floor(duration * fps) + 1) if i / fps < duration]
    times.append(duration)
    frames = []
    for time in times:
        i = bisect_right(starts, time) - 1
        weights = dict.fromkeys(MOUTHS, 0.0)
        if i < 0:
            weights[first] = 1.0
        else:
            start, end, previous, next_mouth = changes[i]
            t = min(1.0, (time - start) / (end - start)) if end > start else 1.0
            amount = t * t * (3 - 2 * t)
            weights[previous], weights[next_mouth] = 1 - amount, amount
        frames.append({"time": time, "weights": weights})
    return {"version": 1, "duration": duration, "fps": fps, "channels": list(MOUTHS), "frames": frames}
