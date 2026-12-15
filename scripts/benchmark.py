"""Benchmark matrix for HEP.Optima backends.

Each configuration runs in a fresh process. A warm-up round is discarded, then
every round runs all configurations in a shuffled order so that slow drifts
(thermal throttling, background load) do not bias one configuration. Every run
is validated bin by bin against the reference histogram; invalid runs are kept
in the raw data and flagged.
"""
import argparse
import json
import os
import platform
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

UPROOT_STEP_SIZES = ["10 MB", "25 MB", "50 MB", "100 MB", "200 MB", "500 MB"]
RDF_THREADS = [1, 2, 4, 6, 8, 12, 16, 20]


def command(backend: str, parameter, data: Path, out: Path) -> list[str]:
    if backend == "uproot":
        return [sys.executable, "-m", "hepoptima.backends.uproot_backend", str(data), str(parameter), str(out)]
    return ["build/cpp/rdf_dimuon", str(data), str(parameter), str(out)]


def run_once(cmd: list[str], out: Path, log: Path) -> tuple[float, float, dict]:
    """Run one process; return wall time (s), peak resident memory (MiB) and its JSON output."""
    with log.open("w") as err:
        start = time.perf_counter()
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=err)
        _, status, usage = os.wait4(proc.pid, 0)
        wall = time.perf_counter() - start
    proc.returncode = os.waitstatus_to_exitcode(status)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\n{log.read_text()}")
    return wall, usage.ru_maxrss / 1024, json.loads(out.read_text())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=Path("data/Run2012BC_DoubleMuParked_Muons.root"))
    parser.add_argument("--reference", type=Path, default=Path("results/reference/reference_summary.json"))
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--quick", action="store_true", help="smoke test: two configurations per backend, one round, no warm-up")
    parser.add_argument("--seed", type=int, default=12341)
    args = parser.parse_args()

    ref = json.loads(args.reference.read_text())
    ref_counts = np.asarray(ref["bin_contents_including_under_overflow"], dtype=np.int64)
    n_events = 61_540_413

    configs = [("uproot", s) for s in UPROOT_STEP_SIZES] + [("rdf", t) for t in RDF_THREADS]
    if args.quick:
        configs = [("uproot", "100 MB"), ("uproot", "500 MB"), ("rdf", 1), ("rdf", 8)]
    rounds = [("warmup", 0)] * (0 if args.quick else 1) + [("measure", r) for r in range(1, (1 if args.quick else args.repeats) + 1)]

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = Path("results/benchmarks") / (stamp + ("-quick" if args.quick else ""))
    work = out_dir / "work"
    work.mkdir(parents=True)

    meta = {
        "started_utc": stamp,
        "git_commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "logical_cpus": os.cpu_count(),
        "data": str(args.data.resolve()),
        "events": n_events,
        "repeats": args.repeats if not args.quick else 1,
        "seed": args.seed,
        "cache_state": "warm (file fits in page cache; not dropped between runs)",
    }

    rng = random.Random(args.seed)
    records = []
    total = len(rounds) * len(configs)
    done = 0
    for kind, number in rounds:
        order = configs[:]
        rng.shuffle(order)
        for backend, parameter in order:
            done += 1
            out = work / "result.json"
            log = work / "stderr.log"
            wall, rss, result = run_once(command(backend, parameter, args.data, out), out, log)
            counts = np.asarray(result["bin_contents_including_under_overflow"], dtype=np.int64)
            valid = bool(np.array_equal(counts, ref_counts) and result["cutflow"]["all"] == n_events)
            rec = {
                "round": kind, "repeat": number, "backend": backend, "parameter": parameter,
                "wall_s": round(wall, 4), "event_loop_s": round(result["wall_time_s_not_a_benchmark"], 4),
                "max_rss_mib": round(rss, 1), "throughput_events_per_s": round(n_events / wall),
                "valid": valid,
            }
            records.append(rec)
            print(f"[{done}/{total}] {kind} {number} {backend} {parameter}: "
                  f"{wall:.2f} s, {rss:.0f} MiB, valid={valid}", flush=True)

    summary = []
    for backend, parameter in configs:
        rows = [r for r in records if r["round"] == "measure" and r["backend"] == backend and r["parameter"] == parameter]
        walls = np.array([r["wall_s"] for r in rows])
        summary.append({
            "backend": backend, "parameter": parameter, "runs": len(rows),
            "all_valid": all(r["valid"] for r in rows),
            "wall_s_median": round(float(np.median(walls)), 3),
            "wall_s_q1": round(float(np.percentile(walls, 25)), 3),
            "wall_s_q3": round(float(np.percentile(walls, 75)), 3),
            "max_rss_mib_median": round(float(np.median([r["max_rss_mib"] for r in rows])), 1),
            "throughput_events_per_s_median": round(n_events / float(np.median(walls))),
        })

    (out_dir / "runs.json").write_text(json.dumps({"meta": meta, "runs": records}, indent=1))
    (out_dir / "summary.json").write_text(json.dumps({"meta": meta, "summary": summary}, indent=1))
    print(f"\nwritten to {out_dir}")
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
