#!/usr/bin/env python3
"""Write two Packmol inputs for staged DEM--NVP aqueous-box construction.

Purpose: pack the four large polymer chains first, then keep their accepted
positions fixed while Packmol adds TIP3P water.  Inputs are the canonical case
JSON plus staged, local PDB filenames.  Outputs are two new Packmol input
files; this utility neither runs Packmol nor creates coordinates.

Packmol 20.010 on the selected server does not support its newer ``pbc`` input
keyword, so the box boundary is not treated as periodic during construction.
GROMACS energy minimization must subsequently check boundary contacts.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from calculate_composition import DEFAULT_CONFIG, calculate


def render_polymer_stage(
    config: dict,
    polymer_pdb: str,
    output_pdb: str,
    tolerance_a: float,
    periodic_boundary: bool,
    box_length_nm: float,
) -> str:
    """Return the first-stage instruction that places whole polymer chains."""
    packing = config["packing"]
    polymer = config["polymer"]
    edge_a = box_length_nm * 10.0
    pbc_line = f"pbc {edge_a:.3f} {edge_a:.3f} {edge_a:.3f}\n" if periodic_boundary else ""
    return f"""# Stage 1: whole-chain placement; generated from {config['case_id']}.
tolerance {tolerance_a:.3f}
filetype pdb
output {output_pdb}
seed {packing['seed']}
{pbc_line}

structure {polymer_pdb}
  number {polymer['chain_count']}
  inside box 0. 0. 0. {edge_a:.3f} {edge_a:.3f} {edge_a:.3f}
end structure
"""


def render_solvation_stage(
    config: dict,
    fixed_polymer_pdb: str,
    water_pdb: str,
    output_pdb: str,
    tolerance_a: float,
    periodic_boundary: bool,
    box_length_nm: float,
) -> str:
    """Return the second-stage instruction that packs water around fixed chains."""
    packing = config["packing"]
    composition = calculate(config)
    edge_a = box_length_nm * 10.0
    pbc_line = f"pbc {edge_a:.3f} {edge_a:.3f} {edge_a:.3f}\n" if periodic_boundary else ""
    return f"""# Stage 2: keep the stage-1 polymer positions and add TIP3P water.
tolerance {tolerance_a:.3f}
filetype pdb
output {output_pdb}
seed {packing['seed'] + 1}
{pbc_line}

structure {fixed_polymer_pdb}
  number 1
  fixed 0. 0. 0. 0. 0. 0.
end structure

structure {water_pdb}
  number {composition['tip3p_water_count']}
  inside box 0. 0. 0. {edge_a:.3f} {edge_a:.3f} {edge_a:.3f}
end structure
"""


def write_new(path: Path, contents: str) -> None:
    """Write a construction input once, preserving any existing attempt."""
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite existing Packmol input: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--polymer-pdb", default="polymer_chain.pdb")
    parser.add_argument("--water-pdb", default="tip3p_water.pdb")
    parser.add_argument(
        "--fixed-polymer-pdb",
        default="packed_polymers.pdb",
        help="Stage-2 polymer PDB, which may be a periodic-coordinate wrapped copy.",
    )
    parser.add_argument(
        "--tolerance-angstrom",
        type=float,
        help="Override the construction-only inter-molecular distance tolerance; record it per attempt.",
    )
    parser.add_argument(
        "--box-length-nm",
        type=float,
        help="Construction-box edge override in nm; record it per attempt and preserve the canonical target config.",
    )
    parser.add_argument(
        "--periodic-boundary",
        action="store_true",
        help="Emit Packmol pbc box dimensions; requires Packmol 20.15 or newer.",
    )
    args = parser.parse_args()

    config = json.loads(args.config.read_text(encoding="utf-8"))
    tolerance_a = args.tolerance_angstrom or float(config["packing"]["packmol_tolerance_angstrom"])
    if tolerance_a <= 0:
        raise ValueError("--tolerance-angstrom must be positive")
    box_length_nm = args.box_length_nm or float(config["packing"]["initial_box_length_nm"])
    if box_length_nm <= 0:
        raise ValueError("--box-length-nm must be positive")
    stage1 = args.output_dir / "stage1_polymers.inp"
    stage2 = args.output_dir / "stage2_solvation.inp"
    write_new(
        stage1,
        render_polymer_stage(
            config,
            args.polymer_pdb,
            "packed_polymers.pdb",
            tolerance_a,
            args.periodic_boundary,
            box_length_nm,
        ),
    )
    write_new(
        stage2,
        render_solvation_stage(
            config,
            args.fixed_polymer_pdb,
            args.water_pdb,
            "packed_system.pdb",
            tolerance_a,
            args.periodic_boundary,
            box_length_nm,
        ),
    )
    print(f"wrote={stage1}")
    print(f"wrote={stage2}")
    print(f"construction_tolerance_angstrom={tolerance_a:.3f}")
    print(f"periodic_boundary={args.periodic_boundary}")
    print(f"construction_box_length_nm={box_length_nm:.3f}")


if __name__ == "__main__":
    main()
