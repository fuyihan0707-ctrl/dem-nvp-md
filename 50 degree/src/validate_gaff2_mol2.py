#!/usr/bin/env python3
"""Validate the net partial charge in an AM1-BCC GAFF2 MOL2 file.

This is a construction check. It does not judge force-field accuracy; it
only verifies that the atom charges parsed from the MOL2 match the expected
formal charge before the topology is built.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def atom_charges(path: Path) -> list[float]:
    """Return partial charges from the MOL2 ATOM section."""
    in_atoms = False
    charges: list[float] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("@<TRIPOS>"):
            if in_atoms:
                break
            in_atoms = line == "@<TRIPOS>ATOM"
            continue
        if not in_atoms or not line:
            continue
        fields = line.split()
        if len(fields) < 9:
            raise ValueError(f"Malformed MOL2 atom line: {raw_line!r}")
        charges.append(float(fields[8]))
    if not charges:
        raise ValueError("No atoms found in the MOL2 ATOM section.")
    return charges


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--expected-charge", type=float, default=0.0)
    parser.add_argument("--tolerance", type=float, default=1.0e-3)
    parser.add_argument("--write", required=True, type=Path)
    args = parser.parse_args()
    if args.write.exists():
        raise FileExistsError(f"Refusing to overwrite {args.write}")
    charges = atom_charges(args.input)
    net_charge = sum(charges)
    error = net_charge - args.expected_charge
    report = {
        "input": str(args.input.resolve()),
        "atom_count": len(charges),
        "expected_formal_charge": args.expected_charge,
        "net_partial_charge": net_charge,
        "charge_error": error,
        "tolerance": args.tolerance,
        "status": "pass" if abs(error) <= args.tolerance else "fail",
    }
    args.write.parent.mkdir(parents=True, exist_ok=True)
    args.write.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit("MOL2 net charge does not match the expected formal charge.")


if __name__ == "__main__":
    main()
