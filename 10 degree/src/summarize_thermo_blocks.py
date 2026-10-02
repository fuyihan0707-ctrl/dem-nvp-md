#!/usr/bin/env python3
"""Summarize a GROMACS energy XVG file in consecutive time blocks.

Purpose and result: test whether temperature, pressure, density, volume and
potential energy still drift before treating a trajectory interval as a
mechanism-analysis window. Inputs: a GROMACS ``gmx energy`` XVG file with a
time column, ordered ``--labels`` for its data columns, and a positive block
count. Output: one new JSON report containing complete-series and block means.

Assumptions and units: XVG time is ps. The units of value columns are supplied
by their labels and retained verbatim; this tool never resamples, smooths, or
discards frames. It uses Python 3.9+ standard library only. Run, for example:
``python3 -B src/summarize_thermo_blocks.py --input production_thermo.xvg
--labels Temperature Pressure Density Volume Potential --blocks 4 --output
thermo_blocks.json``. The report is a numerical construction check, not proof
of thermodynamic equilibrium. Author: Codex. Created: 2026-09-29.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import fmean


def read_xvg(path: Path, expected_columns: int) -> list[list[float]]:
    """Read numeric XVG rows, retaining their original order and values."""
    rows: list[list[float]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line or line.startswith(("#", "@")):
            continue
        values = [float(value) for value in line.split()]
        if len(values) != expected_columns:
            raise ValueError(f"{path}:{line_number}: expected {expected_columns} columns, found {len(values)}")
        rows.append(values)
    if not rows:
        raise ValueError(f"No numeric XVG rows found in {path}")
    return rows


def summarize(rows: list[list[float]], labels: list[str], blocks: int) -> dict:
    """Return whole-series and equal-count consecutive-block arithmetic means."""
    if blocks > len(rows):
        raise ValueError("Block count cannot exceed numeric frame count")
    reports = []
    for block_index in range(blocks):
        start = block_index * len(rows) // blocks
        stop = (block_index + 1) * len(rows) // blocks
        segment = rows[start:stop]
        reports.append(
            {
                "block_index": block_index + 1,
                "frame_count": len(segment),
                "time_ps_start": segment[0][0],
                "time_ps_end": segment[-1][0],
                "means": {label: fmean(row[column + 1] for row in segment) for column, label in enumerate(labels)},
            }
        )
    return {
        "status": "written",
        "frame_count": len(rows),
        "time_ps_start": rows[0][0],
        "time_ps_end": rows[-1][0],
        "complete_series_means": {label: fmean(row[column + 1] for row in rows) for column, label in enumerate(labels)},
        "blocks": reports,
        "interpretation": "Compare blocks for drift; do not treat similar block means as a full convergence proof.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--labels", nargs="+", required=True)
    parser.add_argument("--blocks", type=int, default=4)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.blocks <= 0:
        raise ValueError("--blocks must be positive")
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite existing report: {args.output}")
    rows = read_xvg(args.input, expected_columns=len(args.labels) + 1)
    report = summarize(rows, args.labels, args.blocks)
    report["source_xvg"] = str(args.input.resolve())
    report["labels"] = args.labels
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

