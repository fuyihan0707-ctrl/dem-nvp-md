#!/usr/bin/env python3
"""Write one rigid TIP3P water PDB in Amber/LEaP atom order O, H1, H2."""
from __future__ import annotations

import argparse
from pathlib import Path


PDB = """ATOM      1  O   WAT A   1       0.000   0.000   0.000  1.00  0.00           O\nATOM      2  H1  WAT A   1       0.957   0.000   0.000  1.00  0.00           H\nATOM      3  H2  WAT A   1      -0.240   0.927   0.000  1.00  0.00           H\nTER\nEND\n"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite {args.output}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(PDB, encoding="ascii")
    print(f"written {args.output}")


if __name__ == "__main__":
    main()
