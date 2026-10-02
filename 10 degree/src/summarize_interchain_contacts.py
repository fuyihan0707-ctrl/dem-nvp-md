#!/usr/bin/env python3
"""Summarize pairwise interchain contact XVG files and chain-cluster fractions.

Purpose and result: convert six GROMACS selection time series into per-pair
contact means and a largest-chain-cluster fraction at every frame. Inputs are
``i,j=path.xvg`` pairs whose values are counts of atoms in chain i that lie
within a recorded cutoff of chain j. Output is one new JSON report.

Assumptions and units: time is ps; contact counts are unique atoms from the
first group, not atom-pair counts. A positive count defines a graph edge. The
cutoff is supplied in nm and must be reused for temperature comparisons. Python
3.9+ standard library only. Run with repeated ``--pair-file`` arguments, for
example ``--pair-file 1,2=contacts_12.xvg --cutoff-nm 0.45 --output report``.
This is a small-box association indicator, never a bulk phase-separation
measurement. Author: Codex. Created: 2026-09-29.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import fmean


def read_xvg(path: Path) -> tuple[list[float], list[float]]:
    """Read one time/count XVG series without smoothing or resampling."""
    rows = [line.split() for line in path.read_text(encoding="utf-8").splitlines() if line and not line.startswith(("#", "@"))]
    if not rows or any(len(row) != 2 for row in rows):
        raise ValueError(f"Expected a nonempty two-column XVG file: {path}")
    return [float(row[0]) for row in rows], [float(row[1]) for row in rows]


def largest_fraction(chain_count: int, edges: list[tuple[int, int]]) -> float:
    """Return largest connected-component size divided by total chain count."""
    adjacency = {chain: {chain} for chain in range(1, chain_count + 1)}
    for first, second in edges:
        adjacency[first].add(second)
        adjacency[second].add(first)
    seen: set[int] = set()
    maximum = 0
    for origin in adjacency:
        if origin in seen:
            continue
        frontier, size = [origin], 0
        seen.add(origin)
        while frontier:
            node = frontier.pop()
            size += 1
            for neighbor in adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    frontier.append(neighbor)
        maximum = max(maximum, size)
    return maximum / chain_count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair-file", action="append", required=True, help="Pair/path in the form i,j=series.xvg")
    parser.add_argument("--cutoff-nm", required=True, type=float)
    parser.add_argument("--blocks", default=4, type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.cutoff_nm <= 0 or args.blocks <= 0:
        raise ValueError("Cutoff and block count must be positive")
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite existing output: {args.output}")
    series: dict[tuple[int, int], list[float]] = {}
    times: list[float] | None = None
    for spec in args.pair_file:
        pair_text, path_text = spec.split("=", maxsplit=1)
        first, second = (int(value) for value in pair_text.split(",", maxsplit=1))
        if first >= second or (first, second) in series:
            raise ValueError(f"Pairs must be unique and ordered i<j: {pair_text}")
        candidate_times, values = read_xvg(Path(path_text))
        if times is None:
            times = candidate_times
        elif candidate_times != times:
            raise ValueError("Pair XVG time grids differ")
        series[(first, second)] = values
    assert times is not None
    chain_count = max(max(pair) for pair in series)
    if args.blocks > len(times):
        raise ValueError("Block count cannot exceed frame count")
    fractions = [largest_fraction(chain_count, [pair for pair, values in series.items() if values[frame] > 0]) for frame in range(len(times))]
    blocks = []
    for block in range(args.blocks):
        start, stop = block * len(times) // args.blocks, (block + 1) * len(times) // args.blocks
        blocks.append({"block_index": block + 1, "frame_count": stop - start, "time_ps_start": times[start], "time_ps_end": times[stop - 1], "largest_cluster_fraction_mean": fmean(fractions[start:stop])})
    report = {
        "status": "written", "cutoff_nm": args.cutoff_nm, "chain_count": chain_count,
        "frame_count": len(times), "time_ps_start": times[0], "time_ps_end": times[-1],
        "pair_contact_means": {f"chain_{first}_chain_{second}": fmean(values) for (first, second), values in series.items()},
        "largest_cluster_fraction_mean": fmean(fractions), "blocks": blocks,
        "interpretation": "Positive contact counts define chain connectivity; this is not a macroscopic phase-separation metric.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

