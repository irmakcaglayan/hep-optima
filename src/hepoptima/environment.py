"""Capture the hardware and software environment of a run.

Every benchmark and validation result must be traceable to the machine and
library versions that produced it. This module collects that metadata in a
plain dictionary so it can be stored next to results as JSON.
"""

from __future__ import annotations

import importlib.metadata
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TRACKED_PACKAGES = ("numpy", "scipy", "uproot", "awkward", "vector", "matplotlib")


def _package_version(name: str) -> str | None:
    """Return the installed version of a package or None if it is missing."""
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _root_version() -> str | None:
    """Return the ROOT version if PyROOT is importable.

    ROOT is usually installed by conda and not visible to importlib.metadata,
    so it is queried directly. Importing ROOT takes about a second.
    """
    try:
        import ROOT  # type: ignore[import-not-found]
    except ImportError:
        return None
    return str(ROOT.gROOT.GetVersion())


def _total_memory_bytes() -> int | None:
    """Read total system memory from /proc/meminfo (Linux and WSL only)."""
    meminfo = Path("/proc/meminfo")
    if not meminfo.exists():
        return None
    for line in meminfo.read_text().splitlines():
        if line.startswith("MemTotal:"):
            # The value is reported in kibibytes.
            return int(line.split()[1]) * 1024
    return None


def _cpu_model() -> str | None:
    """Read the CPU model name from /proc/cpuinfo (Linux and WSL only)."""
    cpuinfo = Path("/proc/cpuinfo")
    if not cpuinfo.exists():
        return platform.processor() or None
    for line in cpuinfo.read_text().splitlines():
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return None


def capture_environment(include_root: bool = True) -> dict[str, Any]:
    """Collect environment metadata for a run.

    Args:
        include_root: Query the ROOT version. Set to False to skip the slow
            ROOT import, for example in quick unit tests.

    Returns:
        A JSON-serialisable dictionary.
    """
    release = platform.release()
    packages: dict[str, str | None] = {name: _package_version(name) for name in TRACKED_PACKAGES}
    if include_root:
        packages["root"] = _root_version()

    return {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hepoptima_version": _package_version("hepoptima"),
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "executable": sys.executable,
        },
        "os": {
            "system": platform.system(),
            "release": release,
            "is_wsl": "microsoft" in release.lower(),
        },
        "hardware": {
            "cpu_model": _cpu_model(),
            "logical_cpus": os.cpu_count(),
            "total_memory_bytes": _total_memory_bytes(),
        },
        "packages": packages,
    }
