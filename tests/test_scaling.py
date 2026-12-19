import pytest

from hepoptima.scaling import speedup_and_efficiency


def test_ideal_scaling():
    s, e = speedup_and_efficiency([1, 2, 4], [8.0, 4.0, 2.0])
    assert s == pytest.approx([1.0, 2.0, 4.0])
    assert e == pytest.approx([1.0, 1.0, 1.0])


def test_order_does_not_matter():
    s, e = speedup_and_efficiency([4, 1, 2], [4.0, 10.0, 6.0])
    assert s == pytest.approx([2.5, 1.0, 10 / 6])
    assert e == pytest.approx([0.625, 1.0, 10 / 12])


def test_requires_single_thread_run():
    with pytest.raises(ValueError):
        speedup_and_efficiency([2, 4], [5.0, 3.0])


def test_requires_equal_lengths():
    with pytest.raises(ValueError):
        speedup_and_efficiency([1, 2], [5.0])
