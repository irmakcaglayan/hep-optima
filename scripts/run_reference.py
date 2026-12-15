"""Run the official CMS dimuon spectrum analysis (record 12342) as ground truth.

The reference script is executed as published with one documented change:
the remote XRootD input path is replaced by the verified local copy.
The reference code (GPL v3) is read at run time and is not stored in this repository.
"""
import argparse
import hashlib
import json
import os
import time
from pathlib import Path

REMOTE_PATH = (
    "root://eospublic.cern.ch//eos/opendata/cms/derived-data/"
    "AOD2NanoAODOutreachTool/Run2012BC_DoubleMuParked_Muons.root"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--reference", type=Path, required=True, help="path to dimuonSpectrum.py (v1.4)")
    parser.add_argument("--data", type=Path, required=True, help="verified local ROOT file")
    parser.add_argument("--out", type=Path, required=True, help="output directory")
    args = parser.parse_args()

    reference = args.reference.resolve()
    data = args.data.resolve()
    out = args.out.resolve()

    source = reference.read_text()
    if source.count(REMOTE_PATH) != 1:
        raise SystemExit("expected exactly one remote input path in the reference script")
    patched = source.replace(REMOTE_PATH, str(data))

    import ROOT

    ROOT.gROOT.SetBatch(True)
    out.mkdir(parents=True, exist_ok=True)
    os.chdir(out)  # the reference script writes dimuonSpectrum.pdf to the working directory

    namespace = {"__name__": "__main__"}
    start = time.perf_counter()
    exec(compile(patched, str(reference), "exec"), namespace)
    elapsed = time.perf_counter() - start

    hist = namespace["hist"].GetValue()
    nbins = hist.GetNbinsX()
    axis = hist.GetXaxis()

    root_file = ROOT.TFile("reference_hist.root", "RECREATE")
    hist.Clone("dimuon_mass").Write()
    root_file.Close()

    summary = {
        "reference_script": str(reference),
        "reference_script_sha256": hashlib.sha256(reference.read_bytes()).hexdigest(),
        "data_file": str(data),
        "root_version": ROOT.gROOT.GetVersion(),
        "nbins": nbins,
        "low": axis.GetXmin(),
        "up": axis.GetXmax(),
        "entries": hist.GetEntries(),
        "underflow": hist.GetBinContent(0),
        "overflow": hist.GetBinContent(nbins + 1),
        "in_range_sum": hist.Integral(1, nbins),
        "wall_time_s_not_a_benchmark": round(elapsed, 2),
        "bin_contents_including_under_overflow": [hist.GetBinContent(i) for i in range(nbins + 2)],
    }
    Path("reference_summary.json").write_text(json.dumps(summary, indent=1))

    for key in ("root_version", "nbins", "low", "up", "entries", "underflow", "overflow",
                "in_range_sum", "wall_time_s_not_a_benchmark", "reference_script_sha256"):
        print(f"{key}: {summary[key]}")


if __name__ == "__main__":
    main()