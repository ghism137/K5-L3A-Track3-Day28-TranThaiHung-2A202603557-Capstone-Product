"""ST1 Adapter · Ảnh phiếu giao (hỗ trợ thêm ngày dạng DD.MM.YYYY của portal)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*(DH-\d{3})\b")
_DATE = re.compile(r"Ngày giao:\s*(\S+)")


def _parse_iso_date(raw: str) -> str | None:
    if "▒" in raw:
        return None
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md)."""
    out = {
        "order_id": None,
        "order_bbox": None,
        "delivered_date": None,
        "date_bbox": None,
        "raw_text": [b["text"] for b in blocks],
        "ask_back": False,
    }
    for b in blocks:
        m = _ID.search(b["text"])
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), list(b["bbox"])
        d = _DATE.search(b["text"])
        if d and out["delivered_date"] is None:
            value = _parse_iso_date(d.group(1))
            if value is None:
                continue
            out["delivered_date"], out["date_bbox"] = value, list(b["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out
