"""ST1 Adapter · Giọng nói / Web chat transcript."""
from __future__ import annotations

from product import voice as _base_voice


def parse(transcript: str) -> dict:
    """Bọc bộ phân tích giọng nói chuẩn hoá mã đơn DH-xxx."""
    return _base_voice.parse(transcript)
