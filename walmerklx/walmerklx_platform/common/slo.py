"""Service-Level Objectives (SLOs) specification and evaluation for Walmerklx."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional

import yaml

_REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DEFAULT_SLO_CONFIG_PATH = os.path.join(_REPO_ROOT, "config", "slos.yaml")


@dataclass(frozen=True)
class SloDefinition:
    id: str
    name: str
    category: str
    metric: str
    comparator: str  # ">=", "<=", "<", "=="
    target: float
    unit: str
    window: str
    description: str


def load_slos(path: Optional[str] = None) -> List[SloDefinition]:
    cfg_path = path or DEFAULT_SLO_CONFIG_PATH
    with open(cfg_path, "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    items: List[SloDefinition] = []
    for entry in data.get("slos", []):
        items.append(
            SloDefinition(
                id=str(entry["id"]),
                name=str(entry["name"]),
                category=str(entry["category"]),
                metric=str(entry["metric"]),
                comparator=str(entry["comparator"]),
                target=float(entry["target"]),
                unit=str(entry.get("unit", "")),
                window=str(entry.get("window", "30d")),
                description=str(entry.get("description", "")),
            )
        )
    return items


def _check(actual: float, comparator: str, target: float) -> bool:
    if comparator == ">=":
        return actual >= target
    if comparator == "<=":
        return actual <= target
    if comparator == "<":
        return actual < target
    if comparator == "==":
        return actual == target
    raise ValueError(f"Unsupported SLO comparator: {comparator}")


def evaluate_slos(
    observed: Mapping[str, float],
    *,
    slos: Optional[List[SloDefinition]] = None,
) -> Dict[str, Any]:
    """Evaluate observed measurements against defined SLO targets."""
    definitions = slos if slos is not None else load_slos()
    results: List[Dict[str, Any]] = []
    all_met = True
    for slo in definitions:
        if slo.metric not in observed:
            results.append(
                {
                    "id": slo.id,
                    "name": slo.name,
                    "category": slo.category,
                    "metric": slo.metric,
                    "target": slo.target,
                    "comparator": slo.comparator,
                    "unit": slo.unit,
                    "window": slo.window,
                    "actual": None,
                    "status": "NO_DATA",
                }
            )
            continue
        actual = float(observed[slo.metric])
        met = _check(actual, slo.comparator, slo.target)
        if not met:
            all_met = False
        results.append(
            {
                "id": slo.id,
                "name": slo.name,
                "category": slo.category,
                "metric": slo.metric,
                "target": slo.target,
                "comparator": slo.comparator,
                "unit": slo.unit,
                "window": slo.window,
                "actual": actual,
                "status": "PASS" if met else "BREACH",
            }
        )
    return {
        "overall_status": "PASS" if all_met else "BREACH",
        "total": len(results),
        "slos": results,
    }
