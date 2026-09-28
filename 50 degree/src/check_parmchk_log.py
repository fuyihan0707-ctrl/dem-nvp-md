#!/usr/bin/env python3
"""Stop a preflight build when parmchk2 reports unresolved parameters.

The output is a construction check, not a force-field validation. A passing
file means no configured critical text was found; the generated frcmod still
requires scientific review before production MD.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


CRITICAL_PATTERNS = (
    r"\bATTN\b",
    r"need revision",
    r"\bERROR\b",
    r"\bFATAL\b",
    r"cannot assign",
    r"unknown atom type",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--frcmod", required=True, type=Path)
    parser.add_argument("--write", required=True, type=Path)
    args = parser.parse_args()
    if args.write.exists():
        raise FileExistsError(f"Refusing to overwrite {args.write}")
    log_text = args.log.read_text(encoding="utf-8", errors="replace")
    matches = [
        {"pattern": pattern, "line": line}
        for pattern in CRITICAL_PATTERNS
        for line in log_text.splitlines()
        if re.search(pattern, line, flags=re.IGNORECASE)
    ]
    report = {
        "log": str(args.log.resolve()),
        "frcmod": str(args.frcmod.resolve()),
        "frcmod_exists": args.frcmod.is_file() and args.frcmod.stat().st_size > 0,
        "critical_matches": matches,
        "status": "pass" if not matches and args.frcmod.is_file() and args.frcmod.stat().st_size > 0 else "fail",
        "note": "A pass only clears this text-based gate; inspect the frcmod before production MD.",
    }
    args.write.parent.mkdir(parents=True, exist_ok=True)
    args.write.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit("parmchk2 emitted unresolved-parameter text or no frcmod was created.")


if __name__ == "__main__":
    main()
