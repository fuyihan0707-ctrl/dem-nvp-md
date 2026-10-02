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
| Canonical initial box | 3.2 nm cube; NPT determines final density |
| Construction box | 3.6 nm periodic cube, 1.6 Å Packmol tolerance; a packing aid only |
| Force field | Whole-chain GAFF2 with AM1-BCC charges plus TIP3P |

The polymer graph, atom identities, and chemical assumptions are deliberately the same as the 50 °C project. A separate copy is retained here so that every temperature directory can be copied to the server and remain self-contained.

## Inputs, outputs, and interpretation

Before packing, a frozen local copy of the reviewed GAFF2 topology, one-chain 3D coordinate file, water coordinate file, and topology-to-atom-map check is placed under `build/`. These are parameter assets for the same chemical species, not 50 °C trajectory data. The first outputs are DEM ester and NVP lactam hydration, chain Rg/SASA, interchain contact composition, and largest-cluster fraction. Hydration and contact cutoff definitions must be identical to the 50 °C analysis.

At 10 °C, greater hydration and weaker DEM-DEM contacts relative to 50 °C would support the proposed LCST mechanism. Similar small-box clusters do not disprove LCST; this 3.2 nm system cannot represent optical whiteness, bulk coexistence, or a binodal.

## Commands

Read-only checks:

    python3 -B src/check_environment.py
    python3 -B src/validate_config.py
    python3 -B src/calculate_composition.py
    python3 -B src/build_polymer_graph.py

After RDKit is installed in an authorized environment:

    python3 -B src/generate_initial_conformer.py --output-dir build/rdkit_alt10_seed11054

After the frozen parameter assets exist, build the staged 3.6 nm periodic construction box with Packmol 21.2.3, then minimize and run 200 ps NVT. Use the 2 ns Berendsen NPT file only to relax the construction-box density before 2 ns Parrinello-Rahman NPT and a 20 ns Parrinello-Rahman production block. The MDP files use 283.15 K throughout. The construction box is deliberately larger than the canonical 3.2 nm target because direct packing of four rigid 412-atom chains at 3.2 nm was not feasible; NPT subsequently establishes the density.

For the staged construction inputs:

    python3 -B src/build_staged_packmol_inputs.py --output-dir build/packmol_staged_pbc21_seed11052_3p6nm_tol1p6 --polymer-pdb polymer_chain.pdb --water-pdb tip3p_water.pdb --tolerance-angstrom 1.6 --box-length-nm 3.6 --periodic-boundary

MDP files define EM, 200 ps NVT, 2 ns NPT, and 20 ns production. The selected server image is `Gromacs / 2023.2 / 3.10(ubuntu22.04) / 11.8`, and this project pins `gmx` to GROMACS 2023.2. Save complete `gmx --version`, driver, GPU model, Packmol version, construction dimensions and exact command in every run manifest.

## Evidence boundary

The current configuration is a low-cost screening model. It cannot directly establish an LCST, optical whiteness, bulk coexistence, or a binodal. See AGENTS.md and ../../AGENTS.md for directory and execution rules.
