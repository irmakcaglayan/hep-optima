"""Compare two result files that contain bin_contents_including_under_overflow."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np


def load(path: Path):
    data = json.loads(path.read_text())
    return data, np.asarray(data["bin_contents_including_under_overflow"], dtype=np.int64)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path)
    args = parser.parse_args()

    data_a, counts_a = load(args.a)
    data_b, counts_b = load(args.b)
    if counts_a.shape != counts_b.shape:
        raise SystemExit("the histograms have a different number of bins")

    diff = counts_a - counts_b
    identical = not diff.any()
    print(f"a: {args.a}  entries {counts_a.sum()}  cutflow {data_a.get('cutflow', 'n/a')}")
    print(f"b: {args.b}  entries {counts_b.sum()}  cutflow {data_b.get('cutflow', 'n/a')}")
    print(f"identical: {identical}")
    print(f"bins_differing: {np.count_nonzero(diff)}  abs_diff_sum: {np.abs(diff).sum()}")
    sys.exit(0 if identical else 1)


if __name__ == "__main__":
    main()
