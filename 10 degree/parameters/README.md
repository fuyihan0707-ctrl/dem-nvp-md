# DEM-NVP 10 °C parameter assets

Author: Codex. Created / last updated: 2026-09-22.

chemical_model.json defines the same neutral, hydrogen-capped [DEM-NVP]10
chemical graph as the 50 °C project: 412 explicit atoms, 421 bonds, stable
atom identities, and hydration/contact analysis groups. It contains no
force-field types, partial charges, coordinates, or simulation results.

The 10 °C and 50 °C projects must use the same reviewed whole-chain GAFF2 and
AM1-BCC parameterization. They may use different 3D starting conformers and
must use different packing and velocity seeds.

Required handoff sequence:

1. Generate one initial 3D chain with src/generate_initial_conformer.py.
2. Parameterize the whole capped chain with AmberTools and review every
   parmchk2 missing term.
3. Confirm zero net charge and final GROMACS atom-order agreement with this
   graph.
4. Add the reviewed topology and coordinates locally under this directory
   before preparing the 10 °C Packmol input.

