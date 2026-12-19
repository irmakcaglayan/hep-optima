"""Parallel scaling metrics.

For a run with N threads that takes T(N) seconds:

    speedup(N)    = T(1) / T(N)
    efficiency(N) = speedup(N) / N

Ideal scaling gives speedup(N) = N and efficiency(N) = 1. Real programs fall
below that because of serial parts (Amdahl's law), shared resources such as
memory bandwidth and, on hybrid CPUs, slower efficiency cores.
"""

from __future__ import annotations

from collections.abc import Sequence


def speedup_and_efficiency(
    threads: Sequence[int], wall_s: Sequence[float]
) -> tuple[list[float], list[float]]:
    """Speedup and parallel efficiency relative to the single-thread run.

    Args:
        threads: Thread counts, one per measurement. Must contain 1.
        wall_s: Wall-clock times in seconds, in the same order as threads.

    Returns:
        Two lists in the input order: speedups and efficiencies.

    Raises:
        ValueError: If the lists differ in length or no single-thread run exists.
    """
    # TODO(Irmak): implement.
    # 1. Raise ValueError if len(threads) != len(wall_s).
    # 2. Find the wall time of the run with threads == 1 (raise ValueError if missing).
    # 3. For each (n, t): speedup = t1 / t, efficiency = speedup / n.
    raise NotImplementedError
