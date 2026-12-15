"""ST1 Adapter · Lịch sử bồi thường."""
from __future__ import annotations

from product import memory as _base_memory


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    return _base_memory.history(memory, customer_id, order_id)
