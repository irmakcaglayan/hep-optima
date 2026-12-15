import awkward as ak
import numpy as np
import uproot

from hepoptima.backends.uproot_backend import dimuon_spectrum


def _f32(values):
    return ak.values_astype(ak.Array(values), np.float32)


def test_selection_on_synthetic_file(tmp_path):
    # Three events: opposite-charge pair, same-charge pair, three muons
    muons = ak.zip({
        "pt": _f32([[30.0, 25.0], [20.0, 15.0], [10.0, 10.0, 10.0]]),
        "eta": _f32([[0.5, -0.5], [0.1, 0.2], [0.0, 0.0, 0.0]]),
        "phi": _f32([[0.0, np.pi], [0.0, 1.0], [0.0, 1.0, 2.0]]),
        "mass": _f32([[0.105, 0.105], [0.105, 0.105], [0.105, 0.105, 0.105]]),
        "charge": ak.values_astype(ak.Array([[1, -1], [1, 1], [1, -1, 1]]), np.int32),
    })
    path = tmp_path / "events.root"
    with uproot.recreate(path) as f:
        # Write the flat NanoAOD layout: nMuon, Muon_pt, Muon_eta, ...
        f.mktree(
            "Events",
            {"Muon": "var * {pt: float32, eta: float32, phi: float32, mass: float32, charge: int32}"},
            field_name=lambda outer, inner: f"{outer}_{inner}",
            counter_name=lambda counted: f"n{counted}",
        )
        f["Events"].extend({"Muon": muons})

    keys = uproot.open(path)["Events"].keys()
    assert "nMuon" in keys and "Muon_pt" in keys

    result = dimuon_spectrum(path, bins=100, low=0.25, up=300.0)

    assert result["cutflow"] == {"all": 3, "two_muons": 2, "opposite_charge": 1}
    assert result["counts"].sum() == 1
