"""Compare the uproot backend with the ground truth from the official reference run."""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from hepoptima.backends.uproot_backend import dimuon_spectrum


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--reference-summary", type=Path, default=Path("results/reference/reference_summary.json"))
    parser.add_argument("--out", type=Path, default=Path("results/uproot"))
    parser.add_argument("--mass-dtype", choices=["float32", "float64"], default="float32")
    parser.add_argument("--step-size", default="100 MB")
    args = parser.parse_args()

    ref = json.loads(args.reference_summary.read_text())
    ref_counts = np.asarray(ref["bin_contents_including_under_overflow"], dtype=np.int64)

    start = time.perf_counter()
    result = dimuon_spectrum(args.data, bins=ref["nbins"], low=ref["low"], up=ref["up"],
                             step_size=args.step_size, mass_dtype=args.mass_dtype)
    elapsed = time.perf_counter() - start

    counts = result["counts"]
    diff = counts - ref_counts
    differing = np.flatnonzero(diff)

    report = {
        "mass_dtype": args.mass_dtype,
        "cutflow": result["cutflow"],
        "entries": int(counts.sum()),
        "reference_entries": int(ref["entries"]),
        "underflow": [int(counts[0]), int(ref_counts[0])],
        "overflow": [int(counts[-1]), int(ref_counts[-1])],
        "identical": bool(differing.size == 0),
        "bins_differing": int(differing.size),
        "abs_diff_sum": int(np.abs(diff).sum()),
        "max_abs_diff": int(np.abs(diff).max()),
        "wall_time_s_not_a_benchmark": round(elapsed, 2),
        "first_differing_bins": [
            {"bin": int(i), "ours": int(counts[i]), "reference": int(ref_counts[i])} for i in differing[:50]
        ],
    }
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"comparison_{args.mass_dtype}.json").write_text(json.dumps(report, indent=1))

    for key, value in report.items():
        if key != "first_differing_bins":
            print(f"{key}: {value}")
    for row in report["first_differing_bins"][:10]:
        print(row)


if __name__ == "__main__":
    main()
