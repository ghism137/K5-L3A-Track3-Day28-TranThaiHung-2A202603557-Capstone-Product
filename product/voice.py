"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {
    "không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3",
    "bốn": "4", "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7",
    "bẩy": "7", "tám": "8", "chín": "9",
}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát", re.I)
_TOKEN_RE = re.compile(r"[^\s,.!?]+")


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    candidates: list[tuple[int, dict]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((
            m.start(),
            {"order_id": f"DH-{m.group(2)}", "confidence": 0.95, "evidence": m.group(0), "ask_back": False},
        ))

    low = transcript.lower()
    for pm in _SPOKEN_PREFIX.finditer(low):
        start_after = pm.end()
        digits: list[str] = []
        last_end = start_after
        for tm in _TOKEN_RE.finditer(low, start_after):
            tok = tm.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                last_end = tm.end()
            elif tok in FILLERS:
                last_end = tm.end()
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            span = transcript[pm.start():last_end]
            candidates.append((
                pm.start(),
                {"order_id": "DH-" + "".join(digits), "confidence": 0.8, "evidence": span, "ask_back": False},
            ))

    if candidates:
        candidates.sort(key=lambda item: item[0])
        return candidates[-1][1]

    return {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
