#!/usr/bin/env python3
"""Combine validated Amber molecule topologies with Packmol coordinates.

This writes a GROMACS topology and GRO coordinates for a configuration check.
It preserves each disconnected polymer chain and water molecule as an
independent component; it does not run molecular dynamics.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def must_be_new(path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--polymer-prmtop", required=True, type=Path)
    parser.add_argument("--polymer-inpcrd", required=True, type=Path)
    parser.add_argument("--water-prmtop", required=True, type=Path)
    parser.add_argument("--water-inpcrd", required=True, type=Path)
    parser.add_argument("--packed-pdb", required=True, type=Path)
    parser.add_argument("--polymer-count", required=True, type=int)
    parser.add_argument("--water-count", required=True, type=int)
    parser.add_argument("--box-nm", required=True, type=float)
    parser.add_argument("--top-out", required=True, type=Path)
    parser.add_argument("--gro-out", required=True, type=Path)
    parser.add_argument("--report-out", required=True, type=Path)
    args = parser.parse_args()
    for output in (args.top_out, args.gro_out, args.report_out):
        must_be_new(output)
        output.parent.mkdir(parents=True, exist_ok=True)
    try:
        import parmed
        from parmed.gromacs import GromacsTopologyFile
    except ModuleNotFoundError as exc:
        raise SystemExit("ParmEd is required in the prepared AmberTools environment.") from exc
    polymer = parmed.load_file(str(args.polymer_prmtop), str(args.polymer_inpcrd))
    water = parmed.load_file(str(args.water_prmtop), str(args.water_inpcrd))
    packed = parmed.load_file(str(args.packed_pdb))
    system = parmed.Structure()
    for _ in range(args.polymer_count):
        system += polymer
    for _ in range(args.water_count):
        system += water
    if len(system.atoms) != len(packed.atoms):
        raise ValueError(
            f"Atom-count mismatch: topology has {len(system.atoms)}, Packmol PDB has {len(packed.atoms)}."
        )
    system.coordinates = packed.coordinates
    box_angstrom = args.box_nm * 10.0
    system.box = [box_angstrom, box_angstrom, box_angstrom, 90.0, 90.0, 90.0]
    GromacsTopologyFile.from_structure(system).write(str(args.top_out), combine=None)
    system.save(str(args.gro_out), format="gro", overwrite=False)
    report = {
        "status": "written",
        "polymer_count": args.polymer_count,
        "polymer_atoms_per_chain": len(polymer.atoms),
        "water_count": args.water_count,
        "water_atoms_per_molecule": len(water.atoms),
        "total_atoms": len(system.atoms),
        "packed_pdb_atoms": len(packed.atoms),
        "box_nm": args.box_nm,
        "topology": str(args.top_out.resolve()),
        "coordinates": str(args.gro_out.resolve()),
        "note": "This is a construction artifact. grompp must still pass before MD is attempted.",
    }
    args.report_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

