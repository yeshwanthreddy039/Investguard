"""Risk engine, version 1 (Phase 2 design, 'Risk scoring rules, version 1').

score = min(100, max(floor, sum of capped module totals))
confidence = completed checks / applicable checks

Missing information never adds points; it only lowers confidence.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

ENGINE_VERSION = "engine-1.0"
CAPS = {"message": 50, "payment": 30, "website": 30, "app": 25, "registry": 30, "call": 50}
OFFICIAL_FLOOR = 75
BANDS = ((75, "very_high"), (50, "high"), (25, "caution"), (0, "low"))
KINDS = {"official_match", "warning", "positive", "context", "unknown"}


@dataclass
class Evidence:
    code: str
    module: str
    kind: str
    weight: int = 0
    facts: dict = field(default_factory=dict)
    source: str | None = None
    checked_at: str | None = None
    span: dict | None = None

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(f"unknown evidence kind {self.kind}")
        if self.kind in ("context", "unknown", "official_match"):
            self.weight = 0

    def to_dict(self) -> dict:
        return asdict(self)


def category_for(score: int) -> str:
    for threshold, name in BANDS:
        if score >= threshold:
            return name
    return "low"


def confidence_label(c: float) -> str:
    return "high" if c >= 0.8 else "medium" if c >= 0.5 else "low"


def score(items: list[Evidence], applicable: set[str], completed: set[str]) -> dict:
    module_totals: dict[str, int] = {}
    for it in items:
        if it.kind in ("warning", "positive"):
            module_totals[it.module] = module_totals.get(it.module, 0) + it.weight

    # Each module is capped, and cannot go below zero, so a positive result in
    # one module never cancels warning signs found by another.
    capped = {m: max(0, min(CAPS.get(m, 30), v)) for m, v in module_totals.items()}
    subtotal = sum(capped.values())
    official = [it for it in items if it.kind == "official_match"]
    floor = OFFICIAL_FLOOR if official else 0
    final = min(100, max(floor, subtotal))

    done = completed & applicable
    conf = round(len(done) / len(applicable), 2) if applicable else 0.0
    return {
        "score": final,
        "category": category_for(final),
        "module_totals": capped,
        "floor": floor,
        "floor_reason": official[0].code if official else None,
        "confidence": conf,
        "confidence_label": confidence_label(conf),
        "checks_applicable": sorted(applicable),
        "checks_completed": sorted(done),
        "engine_version": ENGINE_VERSION,
    }
