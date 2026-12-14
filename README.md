# HEP.Optima

**Measure. Validate. Optimize.**

HEP.Optima is an open-source, resource-aware scientific computing framework for benchmarking, validating and optimizing high-energy physics data processing workflows using [CERN Open Data](https://opendata.cern.ch/).

> **Status: pre-alpha.** The project started in December 2026. Nothing in this repository is a validated scientific result yet. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for what is actually done.

HEP.Optima is an independent project. It is not developed, endorsed or supported by CERN or the CMS Collaboration.

## Goals

- Reproduce a published reference analysis on real CMS Open Data
- Cross-check results between independent processing backends
- Measure wall time, peak memory and throughput under different chunk sizes and thread counts
- Turn those measurements into reproducible, hardware-aware processing recommendations

## Data

The first dataset is the CMS DoubleMuParked 2012 NanoAOD file reduced to muons ([record 12341](https://opendata.cern.ch/record/12341), DOI [10.7483/OPENDATA.CMS.LVG5.QT81](https://doi.org/10.7483/OPENDATA.CMS.LVG5.QT81), CC0 1.0). The reference physics analysis is the dimuon spectrum ([record 12342](https://opendata.cern.ch/record/12342), DOI [10.7483/OPENDATA.CMS.AAR1.4NZQ](https://doi.org/10.7483/OPENDATA.CMS.AAR1.4NZQ)).

Datasets are never stored in this repository. They will be downloaded on demand with integrity checks.

## Installation (development)

HEP.Optima is developed on Linux (WSL2 Ubuntu 24.04) with a conda-forge environment, because ROOT is not available from PyPI.

```bash
git clone https://github.com/irmakcaglayan/hep-optima.git
cd hep-optima
conda env create -f environment.yml
conda activate hepoptima
pip install -e . --no-deps
pytest
```

## Usage

```bash
hepoptima --version
hepoptima env          # hardware and software metadata as JSON
```

More commands (`analyze`, `validate`, `benchmark`, `report`) are planned. See [PROJECT_STATUS.md](PROJECT_STATUS.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
