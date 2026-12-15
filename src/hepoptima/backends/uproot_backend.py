"""Dimuon spectrum with uproot and awkward (pure Python backend, no ROOT needed).

Selection follows the reference analysis (CERN Open Data record 12342):
exactly two muons and opposite charge. The invariant mass of the pair is
filled into a fixed-width histogram with ROOT-compatible binning.
"""

from __future__ import annotations

from pathlib import Path

import awkward as ak
import numpy as np
import uproot

from hepoptima.histogram import fill_uniform
from hepoptima.physics.kinematics import invariant_mass

BRANCHES = ["nMuon", "Muon_pt", "Muon_eta", "Muon_phi", "Muon_mass", "Muon_charge"]


def dimuon_spectrum(
    path: str | Path,
    *,
    bins: int = 30000,
    low: float = 0.25,
    up: float = 300.0,
    step_size: str | int = "100 MB",
    mass_dtype: str = "float32",
) -> dict:
    """Process the file chunk by chunk and return the cut flow and histogram.

    mass_dtype: "float32" rounds each mass to 32 bits before binning, as the
    reference does; "float64" keeps full precision.
    """
    if mass_dtype not in ("float32", "float64"):
        raise ValueError("mass_dtype must be 'float32' or 'float64'")

    counts = np.zeros(bins + 2, dtype=np.int64)
    n_all = n_two = n_opposite = 0

    for chunk in uproot.iterate({str(path): "Events"}, BRANCHES, step_size=step_size, library="ak"):
        n_all += len(chunk)

        two = chunk[chunk["nMuon"] == 2]
        n_two += len(two)

        charge = two["Muon_charge"]
        pairs = two[charge[:, 0] != charge[:, 1]]
        n_opposite += len(pairs)
        if len(pairs) == 0:
            continue

        def muon(name: str, i: int) -> np.ndarray:
            return ak.to_numpy(pairs[name][:, i])

        mass = invariant_mass(
            muon("Muon_pt", 0), muon("Muon_eta", 0), muon("Muon_phi", 0), muon("Muon_mass", 0),
            muon("Muon_pt", 1), muon("Muon_eta", 1), muon("Muon_phi", 1), muon("Muon_mass", 1),
        )
        if mass_dtype == "float32":
            mass = mass.astype(np.float32)

        counts += fill_uniform(mass, bins, low, up)

    return {
        "cutflow": {"all": n_all, "two_muons": n_two, "opposite_charge": n_opposite},
        "nbins": bins,
        "low": low,
        "up": up,
        "mass_dtype": mass_dtype,
        "counts": counts,
    }


def _main() -> None:
    """Command line entry: python -m hepoptima.backends.uproot_backend <input> <step_size> <output.json>"""
    import argparse
    import json
    import time

    parser = argparse.ArgumentParser(description=_main.__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("step_size")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    start = time.perf_counter()
    result = dimuon_spectrum(args.input, step_size=args.step_size)
    elapsed = time.perf_counter() - start

    counts = result["counts"]
    args.output.write_text(json.dumps({
        "backend": "uproot",
        "step_size": args.step_size,
        "cutflow": result["cutflow"],
        "nbins": result["nbins"],
        "low": result["low"],
        "up": result["up"],
        "entries": int(counts.sum()),
        "wall_time_s_not_a_benchmark": elapsed,
        "bin_contents_including_under_overflow": counts.tolist(),
    }))


if __name__ == "__main__":
    _main()
