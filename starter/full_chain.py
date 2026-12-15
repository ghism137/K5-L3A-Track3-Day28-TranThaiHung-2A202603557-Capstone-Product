"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    grouped: dict[str, list[bool]] = defaultdict(list)
    for t in traces:
        grouped[t["case_id"]].append(bool(t["checker"]["pass"]))
    return dict(grouped)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    total = sum(len(v) for v in by_case.values())
    if total == 0:
        return 0.0
    solved = sum(1 for v in by_case.values() for ok in v if ok)
    return solved / total


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    solved = sum(1 for v in by_case.values() if v and all(v))
    return solved / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    lo = max(0.0, min(1.0, center - half))
    hi = max(0.0, min(1.0, center + half))
    return (lo, hi)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    if solved == 0:
        return math.inf
    return total_cost / solved


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    s = sorted(values)
    rank = max(1, math.ceil((q / 100.0) * len(s)))
    return float(s[min(rank - 1, len(s) - 1)])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    n_cases = len(by_case)
    k = max((len(v) for v in by_case.values()), default=0)
    n_runs = len(traces)

    case_pass_hat_k = {
        cid: (bool(by_case[cid]) and all(by_case[cid]))
        for cid in sorted(by_case)
    }
    s_cases = sum(1 for ok in case_pass_hat_k.values() if ok)
    lo, hi = wilson_interval(s_cases, n_cases)

    total_cost = sum(float(t.get("cost_vnd", 0.0)) for t in traces)
    solved_runs = sum(1 for v in by_case.values() for ok in v if ok)
    cps = cost_per_solved(total_cost, solved_runs)
    latencies = [float(t.get("latency_ms", 0.0)) for t in traces]

    kind_of_case = {t["case_id"]: t.get("kind", "normal") for t in traces}
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        sub = {cid: by_case[cid] for cid, kd in kind_of_case.items() if kd == kind}
        by_kind[kind] = {
            "cases": len(sub),
            "pass_hat_k": round(pass_hat_k(sub), 4),
        }

    return {
        "n_cases": n_cases,
        "k": k,
        "n_runs": n_runs,
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(lo, 4), round(hi, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": cps if math.isinf(cps) else round(cps, 4),
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass_hat_k,
    }
