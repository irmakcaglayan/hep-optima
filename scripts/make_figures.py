"""Make the publication figures from committed result files.

Reads only files under results/ (no dataset access), so anyone who clones the
repository can regenerate the figures:

    python scripts/make_figures.py

Writes PNG files to figures/.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from hepoptima.scaling import speedup_and_efficiency  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

# Colours: validated categorical slots 1 and 2 of the reference palette,
# text and grid in neutral inks so identity never depends on colour alone.
BLUE = "#257de0"
ORANGE = "#f47230"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"

# Resonance masses in GeV (Particle Data Group values, rounded).
RESONANCES = [
    (r"$\eta$", 0.548),
    (r"$\rho,\omega$", 0.78),
    (r"$\phi$", 1.019),
    (r"J/$\psi$", 3.097),
    (r"$\psi$(2S)", 3.686),
    (r"$\Upsilon$", 9.46),
    ("Z", 91.19),
]


def _style(ax: plt.Axes) -> None:
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(TEXT_2)
    ax.tick_params(colors=TEXT_2, labelcolor=TEXT)


def _latest_benchmark() -> Path:
    return sorted((RESULTS / "benchmarks").glob("*/summary.json"))[-1]


def spectrum() -> Path:
    ref = json.loads((RESULTS / "reference" / "reference_summary.json").read_text())
    contents = np.asarray(ref["bin_contents_including_under_overflow"][1:-1])
    edges = np.linspace(ref["low"], ref["up"], ref["nbins"] + 1)

    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
    ax.stairs(contents, edges, color=BLUE, linewidth=0.8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(ref["low"], ref["up"])
    ax.set_ylim(1, contents.max() * 4)
    for label, mass in RESONANCES:
        i = np.searchsorted(edges, mass) - 1
        peak = contents[max(i - 20, 0): i + 20].max()
        ax.annotate(label, (mass, peak), xytext=(0, 6), textcoords="offset points",
                    ha="center", va="bottom", fontsize=9, color=TEXT)
    ax.set_xlabel("Dimuon invariant mass [GeV]", color=TEXT)
    ax.set_ylabel("Events per bin", color=TEXT)
    ax.set_title("CMS Open Data 2012, opposite-charge dimuon pairs "
                 f"({int(ref['entries']):,} events)", color=TEXT, fontsize=11, loc="left")
    _style(ax)
    fig.tight_layout()
    out = FIGURES / "dimuon_spectrum.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def rdf_scaling() -> Path:
    summary = json.loads(_latest_benchmark().read_text())["summary"]
    rdf = sorted((int(e["parameter"]), e["wall_s_median"]) for e in summary if e["backend"] == "rdf")
    threads = [n for n, _ in rdf]
    speedup, efficiency = speedup_and_efficiency(threads, [t for _, t in rdf])

    fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=150)
    ax.plot(threads, threads, linestyle="--", color=TEXT_2, linewidth=1.2)
    ax.annotate("ideal", (threads[-2], threads[-2]), xytext=(-8, 0), textcoords="offset points",
                ha="right", va="center", fontsize=9, color=TEXT_2)
    ax.plot(threads, speedup, color=BLUE, linewidth=2, marker="o", markersize=6)
    for n, s, eff in zip(threads, speedup, efficiency):
        if n in (threads[-1], max(zip(speedup, threads))[1]):
            ax.annotate(f"{s:.1f}x ({eff:.0%})", (n, s), xytext=(0, -14), textcoords="offset points",
                        ha="center", fontsize=9, color=TEXT)
    ax.set_xticks(threads)
    ax.set_xlabel("Threads (ROOT implicit multithreading)", color=TEXT)
    ax.set_ylabel("Speedup over 1 thread", color=TEXT)
    ax.set_title("C++ RDataFrame scaling, median of 5 runs", color=TEXT, fontsize=11, loc="left")
    _style(ax)
    fig.tight_layout()
    out = FIGURES / "rdf_scaling.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def time_memory() -> Path:
    summary = json.loads(_latest_benchmark().read_text())["summary"]
    fig, ax = plt.subplots(figsize=(7, 4.6), dpi=150)
    for backend, colour, name in (("uproot", ORANGE, "Python (uproot), chunk size"),
                                  ("rdf", BLUE, "C++ RDataFrame, threads")):
        rows = [e for e in summary if e["backend"] == backend]
        x = [e["max_rss_mib_median"] for e in rows]
        y = [e["wall_s_median"] for e in rows]
        ax.plot(x, y, color=colour, linewidth=1.2, marker="o", markersize=7,
                markeredgecolor="white", markeredgewidth=1.5, label=name)
        for k, (e, xi, yi) in enumerate(zip(rows, x, y)):
            # Alternate labels above and below so neighbouring chunk sizes do not collide.
            above = backend == "rdf" or k % 2 == 0
            ax.annotate(str(e["parameter"]), (xi, yi), xytext=(4, 6 if above else -12),
                        textcoords="offset points", fontsize=8, color=TEXT_2)
    ax.set_xlabel("Median peak memory (max RSS) [MiB]", color=TEXT)
    ax.set_ylabel("Median wall time [s]", color=TEXT)
    ax.set_ylim(bottom=0)
    ax.set_title("Time and memory for the full dataset (61.5 M events)", color=TEXT,
                 fontsize=11, loc="left")
    ax.legend(frameon=False, labelcolor=TEXT)
    _style(ax)
    fig.tight_layout()
    out = FIGURES / "time_vs_memory.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def main() -> None:
    FIGURES.mkdir(exist_ok=True)
    for make in (spectrum, rdf_scaling, time_memory):
        print("wrote", make().relative_to(ROOT))


if __name__ == "__main__":
    main()
