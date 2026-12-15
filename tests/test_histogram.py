import numpy as np

from hepoptima.histogram import fill_uniform


def test_underflow_overflow_and_edges():
    counts = fill_uniform([0.1, 0.25, 299.995, 300.0, 1e9, np.nan], 30000, 0.25, 300.0)
    assert counts[0] == 1          # 0.1 is below low
    assert counts[1] == 1          # low itself belongs to the first bin
    assert counts[30000] == 1      # just below up is in the last bin
    assert counts[30001] == 3      # up, above up and NaN go to overflow
    assert counts.sum() == 6


def test_matches_numpy_inside_range():
    rng = np.random.default_rng(42)
    x = rng.uniform(0.25, 300.0, 100_000)
    counts = fill_uniform(x, 100, 0.25, 300.0)
    expected, _ = np.histogram(x, bins=np.linspace(0.25, 300.0, 101))
    assert np.array_equal(counts[1:-1], expected)
    assert counts[0] == 0 and counts[-1] == 0
