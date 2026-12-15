"""ST1 Adapter · Tra cứu điều khoản."""
from __future__ import annotations

from product import knowledge as _base_knowledge


def lookup(policies: list[dict], day: str | None) -> dict:
    return _base_knowledge.lookup(policies, day)
