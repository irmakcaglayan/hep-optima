# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Package layout under `src/hepoptima`
- `hepoptima env` command that prints hardware and software metadata as JSON
- Unit tests for environment capture and the CLI
- `hepoptima.physics.kinematics.invariant_mass` for particle pairs, validated against the Scikit-HEP vector library
- `hepoptima optimize`: measurement-based configuration recommendation for a memory budget and an optional thread limit
- `hepoptima.scaling.speedup_and_efficiency` and scripts/make_figures.py (spectrum, scaling, time against memory)
- Pinned conda environment, Apache 2.0 license and project documentation
