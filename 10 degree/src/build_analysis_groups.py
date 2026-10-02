#!/usr/bin/env python3
"""Build a validated GROMACS index from the reviewed DEM--NVP atom mapping.

Purpose and result: create analysis groups for polymer chains, DEM ester
oxygens, DEM ethyl carbons, NVP lactam oxygens, all water atoms and water
oxygens. Inputs: the reviewable one-chain ``chemical_model.json`` and an
assembled GROMACS GRO file. Outputs: one new ``.ndx`` file plus a JSON manifest
recording every group, atom count and validation result.

Assumptions and units: atom indices are GROMACS one-based atom numbers. The
script replicates the explicit one-chain group indices by whole-chain offsets;
it validates total atom count, four polymer ``MOL`` residues and triplet
``WAT:O,H1,H2`` ordering before writing. Python 3.9+ standard library only.
Run with ``python3 -B src/build_analysis_groups.py --chemical-model ...
--gro ... --chain-count 4 --water-count 420 --output-index groups.ndx
--output-manifest groups.json``. This produces index definitions only, does
not alter coordinates or run GROMACS. Author: Codex. Created: 2026-09-29.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_gro(path: Path) -> list[tuple[str, str]]:
    """Return residue and atom names from fixed-width GRO atom records."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) < 3:
        raise ValueError(f"GRO file is too short: {path}")
    declared = int(lines[1].strip())
    records = lines[2 : 2 + declared]
    if len(records) != declared:
        raise ValueError(f"GRO atom-record count differs from declared count in {path}")
    return [(line[5:10].strip(), line[10:15].strip()) for line in records]


def require_new(*paths: Path) -> None:
    """Prevent overwriting a prior analysis attempt."""
    for path in paths:
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite existing output: {path}")


def write_ndx(path: Path, groups: dict[str, list[int]]) -> None:
    """Write conventional GROMACS index groups in reproducible insertion order."""
    lines: list[str] = []
    for name, indices in groups.items():
        lines.append(f"[ {name} ]\n")
        for start in range(0, len(indices), 15):
            lines.append(" ".join(str(index) for index in indices[start : start + 15]) + "\n")
    path.write_text("".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chemical-model", required=True, type=Path)
    parser.add_argument("--gro", required=True, type=Path)
    parser.add_argument("--chain-count", required=True, type=int)
    parser.add_argument("--water-count", required=True, type=int)
    parser.add_argument("--output-index", required=True, type=Path)
    parser.add_argument("--output-manifest", required=True, type=Path)
    args = parser.parse_args()
    if args.chain_count <= 0 or args.water_count < 0:
        raise ValueError("Chain count must be positive and water count must be non-negative")
    require_new(args.output_index, args.output_manifest)

    model = json.loads(args.chemical_model.read_text(encoding="utf-8"))
    atoms_per_chain = int(model["atom_count"])
    groups_one_chain = model["analysis_groups"]
    gro_atoms = parse_gro(args.gro)
    polymer_atoms = args.chain_count * atoms_per_chain
    expected_total = polymer_atoms + args.water_count * 3
    if len(gro_atoms) != expected_total:
        raise ValueError(f"Expected {expected_total} GRO atoms, found {len(gro_atoms)}")
    if any(residue != "MOL" for residue, _ in gro_atoms[:polymer_atoms]):
        raise ValueError("Polymer GRO records must be contiguous MOL residues")
    for molecule in range(args.water_count):
        start = polymer_atoms + molecule * 3
        if gro_atoms[start : start + 3] != [("WAT", "O"), ("WAT", "H1"), ("WAT", "H2")]:
            raise ValueError(f"Water {molecule + 1} does not match expected WAT:O,H1,H2 order")

    groups: dict[str, list[int]] = {
        "Polymer": list(range(1, polymer_atoms + 1)),
        "Water": list(range(polymer_atoms + 1, expected_total + 1)),
        "Water_O": [polymer_atoms + 1 + 3 * molecule for molecule in range(args.water_count)],
    }
    requested = {
        "DEM_Ester_O": "dem_ester_alkoxy_oxygens",
        "DEM_Carbonyl_O": "dem_ester_carbonyl_oxygens",
        "DEM_Ethyl_C": "dem_ethyl_carbons",
        "NVP_Lactam_O": "nvp_lactam_carbonyl_oxygens",
    }
    for chain in range(args.chain_count):
        offset = chain * atoms_per_chain
        groups[f"Chain_{chain + 1}"] = list(range(offset + 1, offset + atoms_per_chain + 1))
        for output_name, model_name in requested.items():
            replicated = [offset + int(member["index"]) for member in groups_one_chain[model_name]]
            groups.setdefault(output_name, []).extend(replicated)
            groups[f"{output_name}_Chain_{chain + 1}"] = replicated

    args.output_index.parent.mkdir(parents=True, exist_ok=True)
    args.output_manifest.parent.mkdir(parents=True, exist_ok=True)
    write_ndx(args.output_index, groups)
    manifest = {
        "status": "written",
        "chemical_model": str(args.chemical_model.resolve()),
        "gro": str(args.gro.resolve()),
        "chain_count": args.chain_count,
        "atoms_per_chain": atoms_per_chain,
        "water_count": args.water_count,
        "total_atoms": expected_total,
        "validation": "GRO MOL polymer block and WAT:O,H1,H2 triplet ordering verified",
        "groups": {name: {"atom_count": len(indices), "indices": indices} for name, indices in groups.items()},
    }
    args.output_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value["atom_count"] for key, value in manifest["groups"].items()}, indent=2))


if __name__ == "__main__":
    main()

