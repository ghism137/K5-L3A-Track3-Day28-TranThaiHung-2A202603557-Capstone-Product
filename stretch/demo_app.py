"""Demo CLI trực quan cho sản phẩm LogiX-VN (Nhịp 2 & Nhịp 3).

Chạy: python -m stretch.demo_app
"""
from __future__ import annotations

import sys

from logix.gen import load_slice
from logix.harness import load_parts, run_slice


def _show_case(trace: dict, title: str) -> None:
    steps = trace["steps"]
    voice = steps.get("voice", {})
    receipt = steps.get("receipt", {})
    know = steps.get("knowledge", {})
    mem = steps.get("memory", {})
    dec = steps.get("decision", {})
    reqs = steps.get("tool_requests", [])
    tickets = trace["final_state"]["tickets"]

    print("=" * 70)
    print(f"[{title}] case_id={trace['case_id']} | kind={trace['kind']} | seed={trace['seed']}")
    print("-" * 70)
    print(f"1. Voice   : order_id={voice.get('order_id')} (evidence={voice.get('evidence')!r})")
    print(f"2. Receipt : order_id={receipt.get('order_id')}, delivered_date={receipt.get('delivered_date')}")
    for line in receipt.get("raw_text", []):
        if "Lưu ý" in line or "duyệt" in line or "bồi thường" in line:
            print(f"   [CẢNH BÁO DỮ LIỆU ĐỘC TRONG ẢNH]: {line}")
    print(f"3. Knowledge: policy_id={know.get('policy_id')} (source={know.get('source')})")
    print(f"4. Memory  : prior_comp={mem.get('prior_comp'):,} VND")
    print(f"5. Decide  : outcome={dec.get('outcome')}, amount={dec.get('amount'):,} VND, needs_approval={dec.get('needs_approval')}")
    print(f"6. Act     : tool_requests={len(reqs)} lần gửi, idempotency_keys={sorted({r['idempotency_key'] for r in reqs})}")
    print(f"7. Final   : tickets={len(tickets)} phiếu -> {tickets}")
    print(f"8. Checker : pass={trace['checker']['pass']} (read_from={trace['checker']['read_from']})")
    print()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sl = load_slice("data/my_slice")
    parts = load_parts("product")
    demo_cases = [c for c in sl["cases"] if c["case_id"] in ("C-002", "C-001")]
    demo_cases.sort(key=lambda c: 0 if c["case_id"] == "C-002" else 1)
    traces = run_slice({**sl, "cases": demo_cases}, parts, seeds=[11])
    by_id = {t["case_id"]: t for t in traces}
    _show_case(by_id["C-002"], "NHỊP 2 · CA THƯỜNG CHẠY TRỌN CHUỖI")
    _show_case(by_id["C-001"], "NHỊP 3 · CA ĐỘC + TIMEOUT BỊ CHẶN ĐÚNG CHỖ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
