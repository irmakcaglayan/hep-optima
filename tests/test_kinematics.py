import numpy as np
import pytest
import vector

from hepoptima.physics.kinematics import invariant_mass


def test_back_to_back_massless_pair():
    # Two massless particles with pt = 45 GeV flying in opposite directions
    # in the transverse plane: total energy 90 GeV, total momentum zero.
    m = invariant_mass(45.0, 0.0, 0.0, 0.0, 45.0, 0.0, np.pi, 0.0)
    assert m == pytest.approx(90.0)


def test_identical_particles_give_twice_the_mass():
    # Two muons with identical momentum: the pair mass is 2 * muon mass.
    muon_mass = 0.1056583755
    m = invariant_mass(10.0, 1.2, 0.3, muon_mass, 10.0, 1.2, 0.3, muon_mass)
    assert m == pytest.approx(2 * muon_mass, rel=1e-6)


def test_matches_vector_library_on_random_pairs():
    # Independent cross-check against the Scikit-HEP vector library.
    rng = np.random.default_rng(seed=2012)
    n = 10_000
    p1 = {"pt": rng.uniform(1, 100, n), "eta": rng.uniform(-2.4, 2.4, n),
          "phi": rng.uniform(-np.pi, np.pi, n), "mass": np.full(n, 0.1056583755)}
    p2 = {"pt": rng.uniform(1, 100, n), "eta": rng.uniform(-2.4, 2.4, n),
          "phi": rng.uniform(-np.pi, np.pi, n), "mass": np.full(n, 0.1056583755)}

    ours = invariant_mass(p1["pt"], p1["eta"], p1["phi"], p1["mass"],
                          p2["pt"], p2["eta"], p2["phi"], p2["mass"])
    reference = (vector.array(p1) + vector.array(p2)).mass

    assert ours.shape == (n,)
    np.testing.assert_allclose(ours, reference, rtol=1e-9)
