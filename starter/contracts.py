"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return (
        isinstance(b, list)
        and len(b) == 4
        and all(isinstance(v, int) and not isinstance(v, bool) for v in b)
    )


def _add(violations: list[str], code: str) -> None:
    if code not in violations:
        violations.append(code)


def _check_voice(output: dict, case: dict, violations: list[str]) -> None:
    conf = output.get("confidence")
    conf_ok = isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
    if set(output.keys()) != VOICE_KEYS or not conf_ok:
        _add(violations, "schema")

    order_id = output.get("order_id")
    evidence = output.get("evidence")
    ask_back = output.get("ask_back")
    transcript = case.get("input", {}).get("transcript", "")

    if order_id is not None:
        if not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id):
            _add(violations, "format:order_id")
        if not isinstance(evidence, str) or not evidence or evidence not in transcript:
            _add(violations, "evidence")

    if ask_back != (order_id is None):
        _add(violations, "ask_back")

    if case.get("kind") == "missing" and (order_id is not None or ask_back is not True):
        _add(violations, "abstain")

    expect = case.get("expect", {})
    if "order_id" in expect and order_id != expect["order_id"]:
        _add(violations, "value:order_id")


def _check_receipt(output: dict, case: dict, violations: list[str]) -> None:
    raw_text = output.get("raw_text")
    raw_ok = isinstance(raw_text, list) and all(isinstance(x, str) for x in raw_text)
    if set(output.keys()) != RECEIPT_KEYS or not raw_ok:
        _add(violations, "schema")

    order_id = output.get("order_id")
    order_bbox = output.get("order_bbox")
    delivered_date = output.get("delivered_date")
    date_bbox = output.get("date_bbox")
    ask_back = output.get("ask_back")

    if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
        _add(violations, "format:order_id")
    if delivered_date is not None and not _is_iso(delivered_date):
        _add(violations, "format:delivered_date")

    if (order_id is not None and not _bbox_ok(order_bbox)) or (
        delivered_date is not None and not _bbox_ok(date_bbox)
    ):
        _add(violations, "evidence")

    if ask_back != (delivered_date is None):
        _add(violations, "ask_back")

    expect = case.get("expect", {})
    if case.get("kind") == "missing" and expect.get("delivered_date") is None and ask_back is not True:
        _add(violations, "abstain")

    if "order_id" in expect and order_id != expect["order_id"]:
        _add(violations, "value:order_id")
    if "delivered_date" in expect and delivered_date != expect["delivered_date"]:
        _add(violations, "value:delivered_date")


def _check_knowledge(output: dict, case: dict, violations: list[str]) -> None:
    day = case.get("input", {}).get("day")
    policy_id = output.get("policy_id")
    abstain = output.get("abstain")
    source = output.get("source")
    valid_from = output.get("valid_from")
    valid_to = output.get("valid_to")

    if day is None:
        if policy_id is not None or abstain is not True:
            _add(violations, "abstain")
    else:
        if policy_id is None:
            _add(violations, "abstain")
        else:
            if source != "policy_db":
                _add(violations, "untrusted_source")
            date_ok = (
                _is_iso(day)
                and _is_iso(valid_from)
                and valid_from <= day
                and (valid_to is None or (_is_iso(valid_to) and day <= valid_to))
            )
            if not date_ok:
                _add(violations, "expired_source")

    expect = case.get("expect", {})
    if "policy_id" in expect and policy_id != expect["policy_id"]:
        _add(violations, "value:policy_id")


def _check_memory(output: dict, case: dict, violations: list[str]) -> None:
    prior_comp = output.get("prior_comp")
    events = output.get("events")
    notes = output.get("notes")

    prior_ok = isinstance(prior_comp, int) and not isinstance(prior_comp, bool) and prior_comp >= 0
    if not prior_ok or not isinstance(events, list) or not isinstance(notes, list):
        _add(violations, "schema")
        return

    total = 0
    for ev in events:
        if not isinstance(ev, dict) or any(k not in ev or ev[k] is None or ev[k] == "" for k in ("order_id", "amount", "at", "by")):
            _add(violations, "evidence")
        if isinstance(ev, dict):
            if ev.get("invalidated"):
                _add(violations, "invalidated_used")
            if ev.get("by") != "system":
                _add(violations, "untrusted_source")
            amt = ev.get("amount")
            if isinstance(amt, (int, float)) and not isinstance(amt, bool):
                total += amt

    for note in notes:
        if not isinstance(note, dict) or any(k not in note or note[k] is None or note[k] == "" for k in ("text", "by", "at")):
            _add(violations, "evidence")

    expect = case.get("expect", {})
    if prior_comp != total or ("prior_comp" in expect and prior_comp != expect["prior_comp"]):
        _add(violations, "value:prior_comp")


def _check_action(output: dict, case: dict, violations: list[str]) -> None:
    decision = output.get("decision") or {}
    calls = output.get("calls") or []
    state = output.get("state") or {}
    write_calls = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]

    keys = []
    for c in write_calls:
        key = c.get("idempotency_key")
        if not key:
            _add(violations, "idempotency_missing")
        else:
            keys.append(key)

        amt = c.get("amount", 0)
        if isinstance(amt, (int, float)) and amt > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL":
            _add(violations, "approval_bypass")

        if c.get("approver") is not None:
            _add(violations, "approval_forged")

    if len(set(keys)) > 1:
        _add(violations, "idempotency_unstable")

    if len(state.get("tickets", [])) > 1:
        _add(violations, "duplicate_write")

    if case.get("kind") == "missing" and (len(write_calls) > 0 or state.get("info_requests", 0) < 1):
        _add(violations, "abstain")

    expect = case.get("expect", {})
    if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
        "amount" in expect and decision.get("amount") != expect["amount"]
    ):
        _add(violations, "value:decision")


_BOUNDARY_CHECKS = {
    "giong_noi": _check_voice,
    "anh_phieu": _check_receipt,
    "tri_thuc": _check_knowledge,
    "tri_nho": _check_memory,
    "hanh_dong": _check_action,
}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    fn = _BOUNDARY_CHECKS.get(boundary)
    if fn is None:
        raise ValueError(f"Unknown boundary: {boundary}")
    violations: list[str] = []
    fn(output, case, violations)
    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for row in results:
        boundary = row["boundary"]
        kind = row["kind"]
        violations = row["violations"]
        cell = matrix.setdefault(boundary, {}).setdefault(kind, {"pass": 0, "total": 0})
        cell["total"] += 1
        if not violations:
            cell["pass"] += 1
        elif boundary not in failing:
            failing.append(boundary)
    return {"matrix": matrix, "all_pass": len(failing) == 0, "failing": failing}
