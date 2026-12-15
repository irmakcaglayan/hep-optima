"""Fixed-width histogram filling that reproduces ROOT's bin assignment.

ROOT's TAxis::FindBin puts x into bin 1 + int(nbins * (x - low) / (up - low)),
with bin 0 for x < low (underflow) and bin nbins + 1 when x is not below up
(overflow, which also catches NaN). Using the same arithmetic keeps entries
near bin edges in the same bin as the reference.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def fill_uniform(values: ArrayLike, nbins: int, low: float, up: float) -> NDArray[np.int64]:
    """Count values in nbins equal-width bins between low and up.

    Returns an array of length nbins + 2: underflow, the nbins bins, overflow.
    Values are converted to float64 before binning, as ROOT does when it fills
    a TH1D from a 32-bit column.
    """
    x = np.asarray(values, dtype=np.float64)
    index = np.empty(x.shape, dtype=np.int64)

    under = x < low
    over = ~(x < up) & ~under
    inside = ~(under | over)

    index[under] = 0
    index[over] = nbins + 1
    index[inside] = 1 + (nbins * (x[inside] - low) / (up - low)).astype(np.int64)

    return np.bincount(index, minlength=nbins + 2)
