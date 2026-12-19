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
    if len(threads) != len(wall_s):
        raise ValueError("threads and wall_s must have the same length")

    # 1 thread'li ölçümün süresini bul
    t1 = None
    for n, t in zip(threads, wall_s):
        if n == 1:
            t1 = t
    if t1 is None:
        raise ValueError("a single-thread measurement is required")

    speedups = []
    efficiencies = []
    for n, t in zip(threads, wall_s):
        s = t1/t        # speedup formülü
        speedups.append(s)
        efficiencies.append(s/n)   # verim formülü
    return speedups, efficiencies
