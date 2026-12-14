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
    
    pt1 = np.asarray(pt1, dtype=np.float64)
    eta1 = np.asarray(eta1, dtype=np.float64)
    phi1 = np.asarray(phi1, dtype=np.float64)
    mass1 = np.asarray(mass1, dtype=np.float64)
    

    
    px1 = pt1 * np.cos(phi1)
    py1 = pt1 * np.sin(phi1)
    pz1 = pt1 * np.sinh(eta1)
    e1 = np.sqrt(px1**2 + py1**2 + pz1**2 + mass1**2)

   
    pt2 = np.asarray(pt2, dtype=np.float64)
    eta2 = np.asarray(eta2, dtype=np.float64)
    phi2 = np.asarray(phi2, dtype=np.float64)
    mass2 = np.asarray(mass2, dtype=np.float64)

    px2 = pt2 * np.cos(phi2)
    py2 = pt2 * np.sin(phi2)
    pz2 = pt2 * np.sinh(eta2)
    e2 = np.sqrt(px2**2 + py2**2 + pz2**2 + mass2**2)



    m_squared = (e1 + e2)**2 - (px1 + px2)**2 - (py1 + py2)**2 - (pz1 + pz2)**2
    return np.sqrt(np.clip(m_squared, 0, None))
