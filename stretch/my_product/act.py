"""ST1 Adapter · Thực thi ghi phiếu MCP."""
from __future__ import annotations

from product import act as _base_act


def idempotency_key(case_id: str, decision: dict) -> str:
    return _base_act.idempotency_key(case_id, decision)


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    return _base_act.execute(case_id=case_id, decision=decision, server=server)
