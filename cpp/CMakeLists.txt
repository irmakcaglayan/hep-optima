cmake_minimum_required(VERSION 3.20)
project(hepoptima_rdf LANGUAGES CXX)

find_package(ROOT REQUIRED COMPONENTS ROOTDataFrame GenVector)

add_executable(rdf_dimuon rdf_dimuon.cxx)
target_link_libraries(rdf_dimuon PRIVATE ROOT::ROOTDataFrame ROOT::GenVector)
