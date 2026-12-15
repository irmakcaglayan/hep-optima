// Dimuon spectrum with ROOT RDataFrame: the compiled C++ backend of HEP.Optima.
// Same selection and binning as the reference analysis (CERN Open Data record 12342).
// Filters and the mass calculation are compiled C++, not just-in-time strings.

#include <ROOT/RDataFrame.hxx>
#include <ROOT/RVec.hxx>
#include <Math/Vector4D.h>
#include <TROOT.h>

#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>

float dimuonMass(const ROOT::RVecF& pt, const ROOT::RVecF& eta, const ROOT::RVecF& phi, const ROOT::RVecF& mass)
{
    ROOT::Math::PtEtaPhiMVector m1(pt[0], eta[0], phi[0], mass[0]);
    ROOT::Math::PtEtaPhiMVector m2(pt[1], eta[1], phi[1], mass[1]);
    return static_cast<float>((m1 + m2).M());  // 32-bit, as in the reference
}

int main(int argc, char** argv)
{
    if (argc != 4) {
        std::cerr << "usage: rdf_dimuon <input.root> <threads> <output.json>\n";
        return 2;
    }
    const std::string input = argv[1];
    const int threads = std::atoi(argv[2]);
    const std::string output = argv[3];
    if (threads < 1) {
        std::cerr << "threads must be at least 1\n";
        return 2;
    }
    if (threads > 1) {
        ROOT::EnableImplicitMT(threads);  // threads == 1 runs sequentially
    }

    constexpr int bins = 30000;
    constexpr double low = 0.25;
    constexpr double up = 300.0;

    const auto start = std::chrono::steady_clock::now();

    ROOT::RDataFrame df("Events", input);
    auto nAll = df.Count();
    auto twoMuons = df.Filter([](unsigned int n) { return n == 2; }, {"nMuon"});
    auto nTwo = twoMuons.Count();
    auto opposite = twoMuons.Filter([](const ROOT::RVecI& q) { return q[0] != q[1]; }, {"Muon_charge"});
    auto nOpposite = opposite.Count();
    auto hist = opposite.Define("Dimuon_mass", dimuonMass, {"Muon_pt", "Muon_eta", "Muon_phi", "Muon_mass"})
                    .Histo1D({"dimuon_mass", "", bins, low, up}, "Dimuon_mass");

    const auto& h = *hist;  // one event loop fills all booked results
    const double elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();

    std::ofstream out(output);
    out << "{\n";
    out << " \"backend\": \"rdataframe-cpp\",\n";
    out << " \"root_version\": \"" << gROOT->GetVersion() << "\",\n";
    out << " \"threads\": " << threads << ",\n";
    out << " \"cutflow\": {\"all\": " << *nAll << ", \"two_muons\": " << *nTwo
        << ", \"opposite_charge\": " << *nOpposite << "},\n";
    out << " \"nbins\": " << bins << ",\n \"low\": " << low << ",\n \"up\": " << up << ",\n";
    out << " \"entries\": " << static_cast<long long>(h.GetEntries()) << ",\n";
    out << " \"wall_time_s_not_a_benchmark\": " << elapsed << ",\n";
    out << " \"bin_contents_including_under_overflow\": [";
    for (int i = 0; i <= bins + 1; ++i) {
        out << (i ? "," : "") << static_cast<long long>(h.GetBinContent(i));
    }
    out << "]\n}\n";

    std::cout << "cutflow: " << *nAll << " " << *nTwo << " " << *nOpposite << "\n"
              << "entries: " << static_cast<long long>(h.GetEntries()) << "\n"
              << "wall_time_s_not_a_benchmark: " << elapsed << "\n";
    return 0;
}
