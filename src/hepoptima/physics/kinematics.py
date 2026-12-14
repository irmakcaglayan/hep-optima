"""Relativistic kinematics for particle pairs.

Collider data store each particle by its transverse momentum (pt),
pseudorapidity (eta), azimuthal angle (phi) and mass. To combine two
particles we convert them to Cartesian four-momenta (E, px, py, pz),
add them and take the invariant mass of the sum.

Units: GeV for pt, mass and the result. Natural units (c = 1).
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def invariant_mass(
    pt1: ArrayLike,
    eta1: ArrayLike,
    phi1: ArrayLike,
    mass1: ArrayLike,
    pt2: ArrayLike,
    eta2: ArrayLike,
    phi2: ArrayLike,
    mass2: ArrayLike,
) -> NDArray[np.float64]:
    """Invariant mass of the sum of two particles, computed in float64.

    Works element-wise on arrays, so one call handles millions of pairs.

    Steps for each particle:
        px = pt * cos(phi)
        py = pt * sin(phi)
        pz = pt * sinh(eta)
        E  = sqrt(px**2 + py**2 + pz**2 + mass**2)

    Then for the pair:
        M = sqrt((E1 + E2)**2 - (px1 + px2)**2 - (py1 + py2)**2 - (pz1 + pz2)**2)

    Rounding can make the value under the square root slightly negative for
    nearly massless, collinear pairs; clip it at zero before the square root.

    Returns:
        Array of invariant masses in GeV.
    """
    # TODO(Irmak): implement the steps above.
    # Hint: convert every input with np.asarray(x, dtype=np.float64) first.
    raise NotImplementedError
