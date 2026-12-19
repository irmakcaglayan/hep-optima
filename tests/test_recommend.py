import pytest

from hepoptima.recommend import Recommendation, parse_memory, recommend


def entry(backend, parameter, rss, throughput, valid=True):
    return {"backend": backend, "parameter": parameter, "all_valid": valid,
            "wall_s_median": 61_540_413 / throughput, "max_rss_mib_median": rss,
            "throughput_events_per_s_median": throughput}


ENTRIES = [
    entry("uproot", "10 MB", 460.0, 1.9e6),
    entry("uproot", "50 MB", 700.0, 2.0e6),
    entry("rdf", 1, 750.0, 1.6e6),
    entry("rdf", 4, 1300.0, 5.4e6),
    entry("rdf", 8, 2000.0, 8.0e6),
    entry("rdf", 16, 3300.0, 9.8e6),
    entry("rdf", 20, 4000.0, 9.9e6, valid=False),
]


@pytest.mark.parametrize("text, mib", [("4GB", 4096), ("512 MiB", 512), ("2048M", 2048), ("1.5G", 1536)])
def test_parse_memory(text, mib):
    assert parse_memory(text) == pytest.approx(mib)


def test_parse_memory_rejects_garbage():
    with pytest.raises(ValueError):
        parse_memory("lots")


def test_large_budget_picks_fastest_valid():
    rec = recommend(ENTRIES, memory_limit_mib=8192)
    assert isinstance(rec, Recommendation)
    assert (rec.backend, rec.parameter) == ("rdf", 16)  # rdf 20 is faster but not validated


def test_safety_factor_is_applied():
    # 0.8 * 2048 = 1638.4 MiB, so rdf 8 (2000 MiB) no longer fits.
    rec = recommend(ENTRIES, memory_limit_mib=2048)
    assert (rec.backend, rec.parameter) == ("rdf", 4)


def test_thread_limit():
    rec = recommend(ENTRIES, memory_limit_mib=8192, max_threads=8)
    assert (rec.backend, rec.parameter) == ("rdf", 8)


def test_small_budget_falls_back_to_small_chunks():
    rec = recommend(ENTRIES, memory_limit_mib=800)
    assert (rec.backend, rec.parameter) == ("uproot", "10 MB")


def test_nothing_fits():
    assert recommend(ENTRIES, memory_limit_mib=100) is None


def test_tie_prefers_lower_memory():
    tied = [entry("uproot", "a", 900.0, 2.0e6), entry("uproot", "b", 500.0, 2.0e6)]
    assert recommend(tied, memory_limit_mib=4096).parameter == "b"
