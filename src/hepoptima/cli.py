"""Command-line interface for HEP.Optima."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from collections.abc import Sequence

from hepoptima import __version__
from hepoptima.environment import capture_environment
from hepoptima.recommend import load_summary, parse_memory, recommend


def _latest_summary() -> Path:
    candidates = sorted(Path("results/benchmarks").glob("*/summary.json"))
    if not candidates:
        raise SystemExit("no benchmark summary found under results/benchmarks; pass --summary")
    return candidates[-1]


def _cmd_env(args: argparse.Namespace) -> int:
    env = capture_environment(include_root=not args.no_root)
    print(json.dumps(env, indent=2))
    return 0


def _cmd_optimize(args: argparse.Namespace) -> int:
    summary_path = Path(args.summary) if args.summary else _latest_summary()
    limit_mib = parse_memory(args.memory_limit)
    rec = recommend(load_summary(summary_path), limit_mib, args.max_threads, args.safety_factor)
    print(f"Benchmark summary: {summary_path}")
    print(f"Memory budget: {limit_mib:.0f} MiB (usable with safety factor {args.safety_factor}: "
          f"{limit_mib * args.safety_factor:.0f} MiB)")
    if rec is None:
        print("No measured configuration fits this budget.")
        return 1
    label = f"{rec.parameter} threads" if rec.backend == "rdf" else f"chunk size {rec.parameter}"
    print(f"Recommended: {rec.backend}, {label}")
    print(f"  measured median wall time: {rec.wall_s_median:.1f} s")
    print(f"  measured median peak memory: {rec.max_rss_mib_median:.0f} MiB")
    print(f"  measured median throughput: {rec.throughput_events_per_s_median / 1e6:.2f} M events/s")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hepoptima",
        description="Measure. Validate. Optimize. HEP data processing with CERN Open Data.",
    )
    parser.add_argument("--version", action="version", version=f"hepoptima {__version__}")
    subcommands = parser.add_subparsers(dest="command", required=True)

    env_parser = subcommands.add_parser("env", help="print hardware and software metadata as JSON")
    env_parser.add_argument("--no-root", action="store_true", help="skip the ROOT version query")
    env_parser.set_defaults(func=_cmd_env)

    opt_parser = subcommands.add_parser("optimize", help="recommend a measured configuration for a memory budget")
    opt_parser.add_argument("--memory-limit", required=True, help="memory budget, for example 4GB or 1536MiB")
    opt_parser.add_argument("--max-threads", type=int, default=None, help="upper limit on RDataFrame threads")
    opt_parser.add_argument("--safety-factor", type=float, default=0.8, help="fraction of the budget that may be used")
    opt_parser.add_argument("--summary", default=None, help="benchmark summary.json (default: latest)")
    opt_parser.set_defaults(func=_cmd_optimize)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
