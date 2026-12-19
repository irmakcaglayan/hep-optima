# Project Status

Last updated: 2026-12-19

This file records only work that has actually been completed and verified. Planned work is listed separately and must not be read as done.

## Current phase

Phase 4: Research and optimization (ahead of the 25 Dec checkpoint)

## Completed

| Date | Item | Evidence |
|---|---|---|
| 2026-12-10 | Hardware and OS audit | See RESEARCH_HANDOFF.md, "Environment" |
| 2026-12-10 | PyPI names `hepoptima` and `hep-optima` checked | `pip index versions`: no matching distribution |
| 2026-12-10 | WSL2 Ubuntu 24.04 and conda env `hepoptima` installed | Versions recorded in environment.yml |
| 2026-12-14 | GitHub repository created | github.com/irmakcaglayan/hep-optima |
| 2026-12-14 | Repository skeleton verified on the reference machine | `pytest`: 4 passed; `hepoptima env` reports ROOT 6.40.04, Python 3.12.16 and all pinned packages |
| 2026-12-14 | Reference selection read from the official analysis code | See RESEARCH_HANDOFF.md, "Reference analysis" |
| 2026-12-14 | `invariant_mass` implemented (author) | 3 tests passed on the reference machine, including agreement with the Scikit-HEP vector library on 10,000 random pairs (rtol 1e-9) |
| 2026-12-15 | Dataset file verified against the official source | 2,244,449,133 bytes and adler32 `1fa61aca`, both matching the `Content-Length` and `Digest` headers returned by opendata.cern.ch; 61,540,413 entries in `Events` (uproot) |
| 2026-12-15 | Official reference analysis run as ground truth | scripts/run_reference.py; 24,067,843 selected events, all accounted for in range, underflow and overflow; results/reference/reference_summary.json |
| 2026-12-15 | Python (uproot) backend reproduces the reference bin by bin | scripts/compare_reference.py; float32 mode identical in all 30,002 bins including underflow and overflow; results/uproot/comparison_float32.json |
| 2026-12-15 | Compiled C++ RDataFrame backend reproduces the reference bin by bin | cpp/rdf_dimuon.cxx; identical in all 30,002 bins with 1 and 8 threads; results/rdf/rdf_threads1.json and rdf_threads8.json |
| 2026-12-15 | Benchmark matrix measured | scripts/benchmark.py; 14 configurations, warm-up plus 5 shuffled rounds, 84 of 84 runs validated against the reference; results/benchmarks/20261215T154759Z |
| 2026-12-19 | Measurement-based recommendations (`hepoptima optimize`), core logic by the author | 11 tests passed on the reference machine; outputs for 2 GB, 8 GB and 8 GB with at most 8 threads recorded in RESEARCH_HANDOFF.md |
| 2026-12-19 | Scaling metrics (`speedup_and_efficiency`, author) and figures | 4 tests passed on the reference machine; scripts/make_figures.py regenerates figures/*.png from committed results only |
| 2026-12-19 | README rewritten around measured results | Every number links to a committed result file |

## In progress

- None

## Next

1. Interactive website on GitHub Pages driven by the result JSON files

## Milestones

| Target | Milestone |
|---|---|
| 18 Dec 2026 | Python backend reproduces the reference dimuon spectrum |
| 22 Dec 2026 | Cross-check against the C++ RDataFrame backend |
| 25 Dec 2026 | Chunk size and thread benchmarks measured |
| 10 Jan 2027 | Public MVP release: benchmarks, validation, interactive website, documentation, Zenodo DOI |
| 17 Jan 2027 | Expert feedback, final outputs, paper on arXiv |

## Scope decisions

Decided on 2026-12-14:

1. Second backend: a compiled C++ program using ROOT RDataFrame, built with CMake. Fallback to RDataFrame via PyROOT if the 22 Dec checkpoint is at risk
2. Interface: an interactive static website on GitHub Pages (Plotly.js) driven by result JSON files, plus the CLI. The site presents measured results; it does not process data in the browser
3. Academic output: a technical paper submitted to arXiv before 17 Jan 2027. First-time submission requires a personal endorsement from an established arXiv author in the chosen category. A Zenodo DOI for the paper and the software is the guaranteed fallback
4. Development mode: features are built together; core parts are written by the author with review
