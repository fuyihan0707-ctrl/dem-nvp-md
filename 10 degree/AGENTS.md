# DEM-NVP 10 °C MD Agent Guide

This directory is the independent 283.15 K (10 °C) counterpart to the 50 °C DEM-NVP screening model. It uses the same non-crosslinked, neutral, strictly alternating [DEM-NVP]10 chain definition and 60 wt% polymer composition so that temperature is the intended comparison variable.

Do not mix coordinates, topology files, MDP files, run evidence, random seeds, or analysis outputs with 50 degree. The reviewed force-field inputs for the identical chemical species may be copied once into this directory's own `build/parameter_assets/` before packing; record their origin and checksum, then use only this local copy. Each run must use a new runs/<run_id>/ directory and retain its frozen inputs, command, executable versions, log, and result inventory.

Do not concatenate unsaturated DEM and NVP monomer topologies. Parameterize the whole polymerized, hydrogen-capped chain with one reviewed charge model. No GROMACS, Packmol, AmberTools, or installation command may run without explicit authorization.
