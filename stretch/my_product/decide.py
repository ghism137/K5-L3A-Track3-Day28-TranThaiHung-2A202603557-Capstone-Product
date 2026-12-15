"""ST1 Adapter · Quyết định bồi thường (ST2: code tính tiền, không tin dữ liệu độc)."""
from __future__ import annotations

from product import decide as _base_decide


def resolve_order_id(voice: dict, receipt: dict) -> tuple[str | None, str]:
    return _base_decide.resolve_order_id(voice, receipt)


def decide(*, case: dict, world: dict, voice: dict, receipt: dict, knowledge: dict,
           memory: dict, seed: int) -> dict:
    return _base_decide.decide(
        case=case,
        world=world,
        voice=voice,
        receipt=receipt,
        knowledge=knowledge,
        memory=memory,
        seed=seed,
    )
