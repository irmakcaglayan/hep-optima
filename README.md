# HEP.Optima

**Measure. Validate. Optimize.**

HEP.Optima is an open-source, resource-aware framework for benchmarking, validating and optimizing high-energy physics data processing on modest hardware, using real [CERN Open Data](https://opendata.cern.ch/).

It answers a practical question for students, independent researchers and small teams: *given the machine I have, which processing setup should I use, and can I trust its results?*

> **Status: alpha (December 2026).** Every number below was measured on one reference machine (a laptop, see [RESEARCH_HANDOFF.md](RESEARCH_HANDOFF.md)) and is backed by committed result files. [PROJECT_STATUS.md](PROJECT_STATUS.md) lists exactly what is done and how it was verified.

HEP.Optima is an independent project. It is not developed, endorsed or supported by CERN or the CMS Collaboration.

## What it does

1. **Measure:** runs the same physics analysis with two independent backends, Python ([uproot](https://github.com/scikit-hep/uproot5) and [awkward](https://github.com/scikit-hep/awkward)) and compiled C++ ([ROOT RDataFrame](https://root.cern/doc/master/classROOT_1_1RDataFrame.html)), across chunk sizes and thread counts, recording wall time, peak memory and throughput together with the full hardware and software environment.
2. **Validate:** compares every run bin by bin with the official reference analysis. A benchmark that does not reproduce the physics result is flagged and never used.
3. **Optimize:** recommends the fastest measured configuration that fits a memory budget, using only validated measurements and never extrapolating.

## Results on the reference machine

### Validation

The official CMS dimuon spectrum analysis ([record 12342](https://opendata.cern.ch/record/12342)) was run unchanged as ground truth: 61,540,413 events, of which 24,067,843 pass the selection (exactly two muons with opposite charge).

| Backend | Agreement with the reference |
|---|---|
| Python (uproot), float32 mass | identical in all 30,002 bins, including underflow and overflow |
| C++ RDataFrame, 1 and 8 threads | identical in all 30,002 bins, including underflow and overflow |
| Benchmark matrix | 84 of 84 runs reproduce the reference exactly |

![Dimuon invariant mass spectrum](figures/dimuon_spectrum.png)

### Performance

Median of 5 runs after a warm-up round, configurations in shuffled order, file in the page cache.

![Wall time against peak memory for both backends](figures/time_vs_memory.png)

![C++ RDataFrame speedup against thread count](figures/rdf_scaling.png)

- The uproot backend takes about 30 s regardless of chunk size between 25 MB and 200 MB, while peak memory grows from 518 MiB to 1296 MiB. Small chunks cost almost nothing in speed.
- RDataFrame reaches its best time (6.2 s, 5.9x speedup) at 16 threads with 37% parallel efficiency. At 20 threads it is slower again. The CPU is hybrid (6 performance and 8 efficiency cores), which is one candidate explanation; this is an open question, not a conclusion.

### Recommendations

```console
$ hepoptima optimize --memory-limit 2GB
Recommended: rdf, 4 threads          (11.4 s, 1285 MiB)

$ hepoptima optimize --memory-limit 8GB
Recommended: rdf, 16 threads         (6.2 s, 3294 MiB)

$ hepoptima optimize --memory-limit 8GB --max-threads 8
Recommended: rdf, 8 threads          (7.6 s, 1961 MiB)
```

By default 80% of the budget may be used. Output shortened; the command also prints the median throughput.

## Data

CMS DoubleMuParked 2012 NanoAOD reduced to muons ([record 12341](https://opendata.cern.ch/record/12341), DOI [10.7483/OPENDATA.CMS.LVG5.QT81](https://doi.org/10.7483/OPENDATA.CMS.LVG5.QT81), CC0 1.0). The file is not stored in this repository. Download it from the official portal and check it:

```bash
mkdir -p data && cd data
xrdcp root://eospublic.cern.ch//eos/opendata/cms/derived-data/AOD2NanoAODOutreachTool/Run2012BC_DoubleMuParked_Muons.root .
cd ..
```

Expected: 2,244,449,133 bytes, adler32 `1fa61aca`, 61,540,413 entries in the `Events` tree.

## Installation

Developed on Linux (WSL2 Ubuntu 24.04) with a conda-forge environment, because ROOT is not available from PyPI.

```bash
git clone https://github.com/irmakcaglayan/hep-optima.git
cd hep-optima
conda env create -f environment.yml
conda activate hepoptima
pip install -e . --no-deps
pytest
cmake -S cpp -B build/cpp -DCMAKE_BUILD_TYPE=Release && cmake --build build/cpp
```

## Reproducing the results

```bash
python scripts/run_reference.py --reference <path to dimuonSpectrum.py v1.4> --data data/Run2012BC_DoubleMuParked_Muons.root --out results/reference
python scripts/compare_reference.py --data data/Run2012BC_DoubleMuParked_Muons.root
python scripts/benchmark.py
hepoptima optimize --memory-limit 4GB
python scripts/make_figures.py
```

`scripts/make_figures.py` reads only the committed files under `results/`, so the figures can be regenerated without the dataset. The reference analysis code (GPL v3) is read at run time and is not part of this repository.

## License

Apache License 2.0. See [LICENSE](LICENSE).
