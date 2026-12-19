"""Measurement-based configuration recommendations.

HEP.Optima does not guess performance from hardware specifications. It
recommends a configuration only from benchmark runs that were actually
measured and validated against the reference result. A recommendation is
therefore valid for the measured workload on the measured machine; on other
hardware the benchmark should be repeated first.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_MEMORY_UNITS = {"": 1, "B": 1, "K": 1024, "KB": 1024, "KIB": 1024, "M": 1024**2, "MB": 1024**2,
                 "MIB": 1024**2, "G": 1024**3, "GB": 1024**3, "GIB": 1024**3}


@dataclass(frozen=True)
class Recommendation:
    """One measured configuration chosen for a memory budget."""

    backend: str
    parameter: str | int
    wall_s_median: float
    max_rss_mib_median: float
    throughput_events_per_s_median: float


def parse_memory(text: str) -> float:
    """Convert a memory size such as "4GB", "512 MiB" or "2048M" to MiB.

    Binary units are used throughout (1 GB = 1024 MiB), matching how peak
    memory (max RSS) is reported by the benchmark runner.
    """
    match = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*([A-Za-z]*)\s*", text)
    if match is None or match.group(2).upper() not in _MEMORY_UNITS:
        raise ValueError(f"cannot parse memory size: {text!r}")
    return float(match.group(1)) * _MEMORY_UNITS[match.group(2).upper()] / 1024**2


def load_summary(path: str | Path) -> list[dict[str, Any]]:
    """Read the per-configuration entries of a benchmark summary.json."""
    return list(json.loads(Path(path).read_text())["summary"])


def recommend(
    entries: list[dict[str, Any]],
    memory_limit_mib: float,
    max_threads: int | None = None,
    safety_factor: float = 0.8,
) -> Recommendation | None:
    """Choose the fastest validated configuration that fits a memory budget.

    Rules, applied in this order:
        1. Keep only entries whose runs were all validated ("all_valid").
        2. Keep only entries whose median peak memory ("max_rss_mib_median")
           is at most safety_factor * memory_limit_mib. The margin leaves
           room for the operating system and run-to-run variation.
        3. If max_threads is given, drop RDataFrame ("rdf") entries whose
           "parameter" (the thread count) is larger than max_threads.
        4. Among the remaining entries return the one with the highest
           "throughput_events_per_s_median". On a tie prefer lower memory.

    Returns:
        A Recommendation, or None when no measured configuration fits.
    """
    candidates = []
    for e in entries:
        # Rule 1: drop runs that were not validated
        if not e["all_valid"]:
            continue
        # Rule 2: drop configurations that exceed the safe part of the budget
        if e["max_rss_mib_median"] > safety_factor * memory_limit_mib:
            continue
        # Rule 3: drop RDataFrame configurations above the thread limit
        if max_threads is not None and e["backend"] == "rdf" and int(e["parameter"]) > max_threads:
            continue
        candidates.append(e)

    # No measured configuration fits
    if not candidates:
        return None

    # Rule 4: fastest wins; on a tie the negated memory prefers less memory
    best = max(candidates, key=lambda e: (e["throughput_events_per_s_median"], -e["max_rss_mib_median"]))

    return Recommendation(
        backend=best["backend"],
        parameter=best["parameter"],
        wall_s_median=best["wall_s_median"],
        max_rss_mib_median=best["max_rss_mib_median"],
        throughput_events_per_s_median=best["throughput_events_per_s_median"],
    )
