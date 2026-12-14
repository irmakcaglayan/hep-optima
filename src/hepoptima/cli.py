"""Command-line interface for HEP.Optima."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from hepoptima import __version__
from hepoptima.environment import capture_environment


def _cmd_env(args: argparse.Namespace) -> int:
    env = capture_environment(include_root=not args.no_root)
    print(json.dumps(env, indent=2))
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

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
