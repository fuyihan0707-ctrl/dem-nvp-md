# DEM-NVP alternating copolymer in water, 10 °C

Author: Codex. Created / last updated: 2026-09-22.

## Purpose

This is the low-temperature counterpart to DEM-NVP/50 degree. It prepares four neutral, non-crosslinked, strictly alternating [DEM-NVP]10 chains at 283.15 K (10 °C) for a low-cost comparison of local hydration, chain conformation, and interchain association. It does not independently establish an LCST or macroscopic phase separation.

## Canonical model

| Parameter | Value |
| --- | ---: |
| Temperature | 283.15 K (10 °C) |
| Pressure | 1.0 bar |
| Polymer | Four hydrogen-capped [DEM-NVP]10 chains |
| Polymer mass fraction | 0.60 |
| Water | 420 TIP3P molecules, pending final topology mass check |
| Ions | None; user-confirmed pure-water condition |
| Initial box | 3.2 nm cube; NPT determines final density |
| Candidate force field | Whole-chain GAFF2 with AM1-BCC charges plus TIP3P |

The polymer graph, atom identities, and chemical assumptions are deliberately the same as the 50 °C project. A separate copy is retained here so that every temperature directory can be copied to the server and remain self-contained.

## Inputs, outputs, and interpretation

Before packing, this directory requires a reviewed GAFF2 topology, one-chain 3D coordinate file, water coordinate file, and topology-to-atom-map check. The first outputs are DEM ester and NVP lactam hydration, chain Rg/SASA, interchain contact composition, and largest-cluster fraction. Hydration and contact cutoff definitions must be identical to the 50 °C analysis.

At 10 °C, greater hydration and weaker DEM-DEM contacts relative to 50 °C would support the proposed LCST mechanism. Similar small-box clusters do not disprove LCST; this 3.2 nm system cannot represent optical whiteness, bulk coexistence, or a binodal.

## Commands

Read-only checks:

    python3 -B src/check_environment.py
    python3 -B src/validate_config.py
    python3 -B src/calculate_composition.py
    python3 -B src/build_polymer_graph.py

After RDKit is installed in an authorized environment:

    python3 -B src/generate_initial_conformer.py --output-dir build/rdkit_alt10_seed11054

After final topology and coordinates exist:

    python3 -B src/build_packmol_input.py --write build/packmol.inp

MDP files define EM, 200 ps NVT, 2 ns NPT, and 20 ns production. The selected server image is `Gromacs / 2023.2 / 3.10(ubuntu22.04) / 11.8`, and this project pins `gmx` to GROMACS 2023.2. Save complete `gmx --version`, driver, GPU model, and Packmol version in every run manifest; verify the image-label fields rather than assuming their meaning. These are candidate controls only; no simulation, topology, coordinate, or parameterized force field exists yet.

## Evidence boundary

The current configuration is a model specification. It is neither a completed simulation nor a validated physical result. See AGENTS.md and ../../AGENTS.md for directory and execution rules.
