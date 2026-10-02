#!/usr/bin/env python3
"""Write a charge-neutral MOL2 copy with a uniformly distributed correction.

The input file is never changed. Charges are handled as Decimal values so that
the output audit reports the charge represented in the written MOL2 text.
"""
from __future__ import annotations

import argparse
import json
from decimal import Decimal, ROUND_HALF_EVEN, getcontext
from pathlib import Path


getcontext().prec = 40


def atom_line_indexes(lines: list[str]) -> list[int]:
    """Return line indexes in the MOL2 ATOM section."""
    inside_atoms = False
    indexes: list[int] = []
    for index, line in enumerate(lines):
        marker = line.strip()
        if marker.startswith("@<TRIPOS>"):
            if inside_atoms:
                break
            inside_atoms = marker == "@<TRIPOS>ATOM"
            continue
        if inside_atoms and marker:
            indexes.append(index)
    if not indexes:
        raise ValueError("No MOL2 ATOM section found.")
    return indexes


def charge_from_line(line: str) -> Decimal:
    fields = line.split()
    if len(fields) < 9:
        raise ValueError(f"Malformed MOL2 atom line: {line!r}")
    return Decimal(fields[8])


def replace_charge(line: str, charge: Decimal, precision: int) -> str:
    fields = line.split()
    if len(fields) < 9:
        raise ValueError(f"Malformed MOL2 atom line: {line!r}")
    fields[8] = f"{charge:.{precision}f}"
    return " ".join(fields) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--target-charge", type=Decimal, default=Decimal("0"))
    parser.add_argument("--precision", type=int, default=12)
    args = parser.parse_args()
    if args.output.exists() or args.report.exists():
        raise FileExistsError("Refusing to overwrite an existing output or report.")
    if args.precision < 8:
        raise ValueError("Use at least eight decimal places for charge closure.")

    lines = args.input.read_text(encoding="utf-8").splitlines(keepends=True)
    indexes = atom_line_indexes(lines)
    original_charges = [charge_from_line(lines[index]) for index in indexes]
    original_total = sum(original_charges, Decimal("0"))
    exact_delta = (args.target_charge - original_total) / Decimal(len(indexes))
    quantum = Decimal("1").scaleb(-args.precision)
    written_delta = exact_delta.quantize(quantum, rounding=ROUND_HALF_EVEN)
    written_charges = [
        (charge + written_delta).quantize(quantum, rounding=ROUND_HALF_EVEN)
        for charge in original_charges
    ]
    closure = args.target_charge - sum(written_charges, Decimal("0"))
    written_charges[-1] += closure

    for index, charge in zip(indexes, written_charges):
        lines[index] = replace_charge(lines[index], charge, args.precision)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(lines), encoding="utf-8")
    report = {
        "input": str(args.input.resolve()),
        "output": str(args.output.resolve()),
        "atom_count": len(indexes),
        "target_charge_e": str(args.target_charge),
        "original_charge_e": str(original_total),
        "exact_uniform_delta_e_per_atom": str(exact_delta),
        "written_uniform_delta_e_per_atom": str(written_delta),
        "last_atom_rounding_closure_e": str(closure),
        "written_charge_e": str(sum(written_charges, Decimal("0"))),
        "precision_decimal_places": args.precision,
        "status": "pass" if sum(written_charges, Decimal("0")) == args.target_charge else "fail",
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit("Written MOL2 charge does not equal the requested target.")


if __name__ == "__main__":
    main()
