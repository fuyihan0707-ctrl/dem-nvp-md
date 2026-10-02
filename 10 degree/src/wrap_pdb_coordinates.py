#!/usr/bin/env python3
"""Wrap PDB atom coordinates into an orthorhombic periodic construction box.

Purpose: make a new coordinate-file copy acceptable as a fixed molecule to
Packmol PBC packing. Inputs: PDB ATOM/HETATM coordinates in Angstrom and a
positive cubic box edge in nm. Output: a new PDB whose atom coordinates are
mapped into [0, edge) in every direction. It preserves atom order and all
non-coordinate records, does not alter force-field data, and refuses to
overwrite an existing output file.
"""
from __future__ import annotations

import argparse
from pathlib import Path


def wrap_coordinate(value: float, edge_a: float) -> float:
    """Return a coordinate in [0, edge_a), avoiding a printed upper endpoint."""
    wrapped = value % edge_a
    return 0.0 if wrapped >= edge_a - 0.0005 else wrapped


def wrap_line(line: str, edge_a: float) -> str:
    """Wrap one fixed-column PDB ATOM/HETATM record, leaving other fields intact."""
    if not line.startswith(("ATOM  ", "HETATM")):
        return line
    try:
        x, y, z = (float(line[start:end]) for start, end in ((30, 38), (38, 46), (46, 54)))
    except ValueError as exc:
        raise ValueError(f"Cannot parse PDB coordinates: {line.rstrip()}") from exc
    return f"{line[:30]}{wrap_coordinate(x, edge_a):8.3f}{wrap_coordinate(y, edge_a):8.3f}{wrap_coordinate(z, edge_a):8.3f}{line[54:]}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-pdb", required=True, type=Path)
    parser.add_argument("--output-pdb", required=True, type=Path)
    parser.add_argument("--box-length-nm", required=True, type=float)
    args = parser.parse_args()
    if args.box_length_nm <= 0:
        raise ValueError("--box-length-nm must be positive")
    if args.output_pdb.exists():
        raise FileExistsError(f"Refusing to overwrite existing output: {args.output_pdb}")
    edge_a = args.box_length_nm * 10.0
    lines = args.input_pdb.read_text(encoding="utf-8").splitlines(keepends=True)
    wrapped_count = sum(line.startswith(("ATOM  ", "HETATM")) for line in lines)
    if wrapped_count == 0:
        raise ValueError("Input PDB contains no ATOM/HETATM records")
    args.output_pdb.parent.mkdir(parents=True, exist_ok=True)
    args.output_pdb.write_text("".join(wrap_line(line, edge_a) for line in lines), encoding="utf-8")
    print(f"wrapped_atom_records={wrapped_count}")
    print(f"box_length_nm={args.box_length_nm:.3f}")
    print(f"output={args.output_pdb}")


if __name__ == "__main__":
    main()

