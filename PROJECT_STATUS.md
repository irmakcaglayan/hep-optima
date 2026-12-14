# Project Status

Last updated: 2026-12-14

This file records only work that has actually been completed and verified. Planned work is listed separately and must not be read as done.

## Current phase

Phase 1: Foundation (planned 10–12 Dec 2026, **behind schedule**)

## Completed

| Date | Item | Evidence |
|---|---|---|
| 2026-12-10 | Hardware and OS audit | See RESEARCH_HANDOFF.md, "Environment" |
| 2026-12-10 | PyPI names `hepoptima` and `hep-optima` checked | `pip index versions`: no matching distribution |
| 2026-12-10 | WSL2 Ubuntu 24.04 and conda env `hepoptima` installed | Versions recorded in environment.yml |
| 2026-12-14 | GitHub repository created | github.com/irmakcaglayan/hep-optima |
| 2026-12-14 | Repository skeleton verified on the reference machine | `pytest`: 4 passed; `hepoptima env` reports ROOT 6.40.04, Python 3.12.16 and all pinned packages |
| 2026-12-14 | Reference selection read from the official analysis code | See RESEARCH_HANDOFF.md, "Reference analysis" |

## In progress

- Dataset download from the official CERN Open Data portal over HTTPS (started 2026-12-14; slow transfer, resumable)

## Next

1. Verify the downloaded file: size, event count (61,540,413 expected) and checksum against the portal
2. Run the official reference analysis unchanged and store its histogram as ground truth
3. Python (uproot) backend for the dimuon spectrum

## Milestones

| Target | Milestone |
|---|---|
| 25 Dec 2026 | Reference reproduced with the Python backend and cross-checked against ROOT RDataFrame |
| 10 Jan 2027 | Public MVP release: benchmarks, validation, HTML report, documentation |
| 17 Jan 2027 | Expert feedback, final outputs, technical report draft |

## Scope decisions pending

Proposed on 2026-12-14 because of the reduced time budget; awaiting approval:

1. Second backend uses ROOT RDataFrame via PyROOT instead of a separately compiled C++ program
2. The interface is the CLI plus a static HTML report instead of an interactive dashboard
3. The paper target by 17 Jan is a technical report draft; JOSS and journal submissions come later
