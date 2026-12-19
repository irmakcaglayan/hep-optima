# Technical and Research Handoff

Last updated: 2026-12-14

This document collects the technical facts that the academic write-up depends on. It contains no benchmark or validation results yet because none have been produced.

## Development stage

Phase 1 (Foundation). Environment and repository set up; no physics analysis run yet.

## Environment (reference machine)

| Item | Value |
|---|---|
| Machine | HP Victus 16-r0xxx laptop |
| CPU | Intel Core i7-13700H, 14 cores (6 performance and 8 efficiency), 20 logical CPUs |
| Physical memory | 15.7 GB |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU, 8 GB (not used in the MVP) |
| Host OS | Windows 11 Pro, build 26200 |
| Linux environment | WSL2, Ubuntu 24.04.5 LTS, kernel 6.18.58.1-microsoft-standard-WSL2 |
| Memory visible to WSL2 | 7.6 GiB plus 2.0 GiB swap (WSL2 default) |
| Logical CPUs visible to WSL2 | 20 |
| ROOT | 6.40.04 (conda-forge) |
| uproot | 5.7.9 |
| awkward | 2.15.1 |
| vector | 1.9.1 |
| numpy | 2.5.5 |
| CMake | 4.5.1 |
| C++ compiler | conda-forge gcc 15.3.0 |

## Dataset

- CMS DoubleMuParked 2012 NanoAOD reduced to muons, record 12341, DOI 10.7483/OPENDATA.CMS.LVG5.QT81, CC0 1.0
- Stated on the record page: 61,540,413 events, 1 file, 2.1 GiB, tree `Events`, branches nMuon, Muon_pt, Muon_eta, Muon_phi, Muon_mass and Muon_charge
- Local copy verified on 2026-12-15: 2,244,449,133 bytes, adler32 `1fa61aca` (matches the `Digest: adler32` header from opendata.cern.ch, requested with `Want-Digest: adler32`), 61,540,413 entries in `Events`

## Reference analysis

- Dimuon spectrum, record 12342, DOI 10.7483/OPENDATA.CMS.AAR1.4NZQ, code under GPL v3 (run unchanged, not copied into this repository)
- The reference repository specifies ROOT 6.28.00; our environment uses ROOT 6.40.04. Whether results agree across versions is an open check.
- Selection in the reference code (dimuonSpectrum.py): events with exactly two muons (`nMuon == 2`) and opposite charge (`Muon_charge[0] != Muon_charge[1]`)
- Invariant mass in the reference code: mass of the sum of two `ROOT::Math::PtEtaPhiMVector` four-vectors built from pt, eta, phi and mass of each muon
- Reference code version: tag v1.4, commit bfb06d6e1b391288445b74f4be9376a40fa642a8 of github.com/cms-opendata-analyses/DimuonSpectrumNanoAODOutreachAnalysis
- Histogram binning (identical in dimuonSpectrum.py and dimuonSpectrum.C): 30000 equal-width bins from 0.25 to 300.0 GeV, bin width about 0.00999 GeV; logarithmic axes are used for display only
- Both reference versions (Python and C++) return the dimuon mass as float (32-bit); HEP.Optima computes it in float64. Entries close to a bin edge may fall in a neighbouring bin, so the comparison needs a defined tolerance

## Data access

- Official source: CERN Open Data portal, EOS path `/eos/opendata/cms/derived-data/AOD2NanoAODOutreachTool/Run2012BC_DoubleMuParked_Muons.root`, read over HTTPS from opendata.cern.ch
- The record page documents `xrdcp` from `root://eospublic.cern.ch`; the XRootD client is not part of our conda environment, so HTTPS is used
- A copy with the same file name and size is hosted on root.cern for ROOT benchmarks; it is not used, to keep a single official provenance

## Methodological notes for academic review

1. Benchmarks run inside a WSL2 virtual machine whose memory limit (7.6 GiB) is half of physical memory. Results describe this configuration, not native Linux.
2. The CPU is hybrid (performance and efficiency cores). Thread scaling is not expected to be linear beyond the performance cores; this must be considered when interpreting speedup and parallel efficiency.
3. Data will be stored on the WSL2 ext4 file system, not on the Windows drive, to avoid cross-file-system I/O overhead.
4. Laptop measurements are sensitive to power mode and thermal throttling. Runs will be repeated and reported with median and spread.

## Implemented algorithms

- Invariant mass of a particle pair (`hepoptima.physics.kinematics.invariant_mass`): converts (pt, eta, phi, mass) to Cartesian four-momenta in float64 and returns sqrt(max(0, (E1 + E2)^2 - |p1 + p2|^2)). Unit tests: back-to-back massless pair gives 90 GeV; identical momenta give twice the muon mass; agreement with the vector library on 10,000 random pairs within rtol 1e-9
- ROOT-compatible fixed-width histogram (`hepoptima.histogram.fill_uniform`): bin 1 + int(nbins * (x - low) / (up - low)), bin 0 for x below low, bin nbins + 1 for x not below up (including NaN). Tests cover edges, underflow, overflow, NaN and agreement with NumPy inside the range
- uproot backend (`hepoptima.backends.uproot_backend.dimuon_spectrum`): chunked reading with uproot.iterate, selection with awkward arrays. Tested on a synthetic three-event file in the NanoAOD layout
- Compiled RDataFrame backend (`cpp/rdf_dimuon.cxx`): command line `rdf_dimuon <input.root> <threads> <output.json>`; writes the cut flow and bin contents in the same JSON layout as the reference summary. Any two result files are compared with scripts/compare_histograms.py
- Configuration recommendation (`hepoptima.recommend.recommend`, CLI `hepoptima optimize`): from a benchmark summary keep only fully validated configurations whose median peak RSS is at most safety_factor (default 0.8) times the memory budget, optionally drop RDataFrame configurations above a thread limit, then choose the highest median throughput, breaking ties by lower memory. It never extrapolates: recommendations exist only for measured configurations on the measured machine. 11 unit tests

## Results

### Reference run (ground truth), 2026-12-15

- Official dimuonSpectrum.py (v1.4) executed by scripts/run_reference.py with one change: the input path points to the verified local copy. ROOT 6.40.04, one thread (reference default), batch mode
- Cut flow: 61,540,413 events; 31,104,343 with exactly two muons (50.54 %); 24,067,843 with opposite charge (77.38 % of the previous step)
- Histogram: 24,067,843 entries = 23,947,405 in range + 112,529 underflow (below 0.25 GeV) + 7,909 overflow (above 300 GeV)
- Bin contents including underflow and overflow are stored in results/reference/reference_summary.json; reference script SHA-256 658aec81a691e86d3da1c5f2abe46071e680b3abe462875093f8ad1738e41263
- Not yet checked: agreement with ROOT 6.28.00, the version specified by the reference repository

### Python (uproot) backend against the reference, 2026-12-15

- Same selection and binning; invariant mass computed in float64 with hepoptima.physics.kinematics and filled with hepoptima.histogram.fill_uniform, which reproduces ROOT's TAxis::FindBin arithmetic
- Cut flow identical to the reference: 61,540,413; 31,104,343; 24,067,843
- float32 mode (mass rounded to 32 bits as in the reference): identical in all 30,002 bins including underflow and overflow
- float64 mode: identical cut flow, entry count, underflow and overflow; 2,380 bins differ with a summed absolute difference of 3,364, that is at least 1,682 entries (about 0.007 %) moved to a neighbouring bin (net bin differences cannot show migrations that cancel within one bin), maximum difference 9 entries in one bin
- Conclusion: the reference result is reproduced exactly by an independent implementation without ROOT, and the only differences observed come from rounding the mass to 32 bits before binning

### Compiled C++ RDataFrame backend against the reference, 2026-12-15

- cpp/rdf_dimuon.cxx, built with CMake and conda-forge gcc 15.3.0 against ROOT 6.40.04 (Release build). Filters and the mass calculation are compiled C++ functions rather than just-in-time strings; the mass is returned as float as in the reference
- Cut flow identical to the reference with 1 thread (sequential, implicit multi-threading off) and with 8 threads
- Histogram identical to the reference in all 30,002 bins in both runs, so multi-threaded execution does not change the result
- Three independent implementations (reference PyROOT with just-in-time code, HEP.Optima uproot in float32 mode, HEP.Optima compiled RDataFrame) agree exactly

### Benchmark matrix, 2026-12-15 (results/benchmarks/20261215T154759Z)

- Method: scripts/benchmark.py; each configuration in a fresh process; one discarded warm-up round, then 5 rounds with the configuration order shuffled per round (seed 12341); wall time measured from process start to exit; peak resident memory from wait4; warm page cache; laptop on mains power in the best-performance power mode
- Validation: all 84 runs (14 warm-up and 70 measured) produced a histogram identical to the reference in all 30,002 bins
- uproot step size (median wall time, median peak memory): 10 MB 32.2 s, 460 MiB; 25 MB 30.8 s, 518 MiB; 50 MB 30.5 s, 704 MiB; 100 MB 30.7 s, 806 MiB; 200 MB 30.9 s, 1296 MiB; 500 MB 35.7 s, 2598 MiB. Time is flat within about 1 % from 25 to 200 MB while memory grows with step size; 500 MB is 17 % slower
- Compiled RDataFrame threads (median wall time, speedup over 1 thread, peak memory): 1: 37.1 s, 1.00, 756 MiB; 2: 20.3 s, 1.83, 918 MiB; 4: 11.4 s, 3.26, 1285 MiB; 6: 8.9 s, 4.15, 1657 MiB; 8: 7.6 s, 4.87, 1961 MiB; 12: 6.9 s, 5.42, 2639 MiB; 16: 6.2 s, 5.94, 3294 MiB; 20: 6.8 s, 5.48, 4053 MiB
- Observations: fastest at 16 threads; 20 threads is slower and more variable; memory grows by about 170 MiB per thread; 8 threads reach 82 % of the best throughput with 60 % of the memory used at 16 threads
- Open points, not conclusions: whether the scaling limit comes from the hybrid core layout or from memory pressure near the 7.6 GiB WSL2 limit; total wall time includes start-up cost, so the single-thread comparison between uproot and RDataFrame needs the event-loop times before any claim

### Recommendations from the 2026-12-15 benchmark matrix, 2026-12-19

Output of `hepoptima optimize` on the reference machine (safety factor 0.8):

| Budget | Usable | Recommended | Median wall time | Median peak RSS | Median throughput |
|---|---|---|---|---|---|
| 2 GB | 1638 MiB | RDataFrame, 4 threads | 11.4 s | 1285 MiB | 5.40 M events/s |
| 8 GB | 6554 MiB | RDataFrame, 16 threads | 6.2 s | 3294 MiB | 9.85 M events/s |
| 8 GB, at most 8 threads | 6554 MiB | RDataFrame, 8 threads | 7.6 s | 1961 MiB | 8.08 M events/s |

### RDataFrame parallel scaling (same benchmark matrix), 2026-12-19

Speedup T(1)/T(N) and parallel efficiency speedup/N from median wall times:

| Threads | 1 | 2 | 4 | 6 | 8 | 12 | 16 | 20 |
|---|---|---|---|---|---|---|---|---|
| Median wall time [s] | 37.1 | 20.3 | 11.4 | 8.9 | 7.6 | 6.9 | 6.2 | 6.8 |
| Speedup | 1.00 | 1.83 | 3.26 | 4.15 | 4.87 | 5.42 | 5.94 | 5.48 |
| Efficiency | 1.00 | 0.91 | 0.81 | 0.69 | 0.61 | 0.45 | 0.37 | 0.27 |

Open questions: how much of the loss comes from serial work (start-up, JIT, file open), memory bandwidth, the hybrid core layout or WSL2 scheduling. Separating start-up time from event-loop time is needed before any of these is claimed.

Observations for academic review: with a 2 GB budget the 6-thread configuration (1657 MiB) misses the usable budget by 19 MiB, so the safety factor decides the outcome; capping at 8 threads costs about 23% in wall time and saves about 40% in peak memory compared with 16 threads; 20 threads were slower than 16 in this matrix.

## Known limitations

- Single reference machine
- Dataset is an outreach-oriented reduction (muons only) of CMS data

## Open scientific questions

- Acceptable floating-point tolerance for histogram comparison between backends (input stored as float32)

## Next steps

See PROJECT_STATUS.md.
