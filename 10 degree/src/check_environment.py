#!/usr/bin/env python3
"""Report GROMACS 2023.2 and Packmol prerequisites without changing state.

Purpose: record executable paths and verify the installed GROMACS version before
a run. Inputs: command names and expected version. Output: JSON on stdout. It
does not install, download, write files, pack coordinates, or run molecular dynamics.
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
from typing import Optional, Tuple


def gromacs_version(command: str, path: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """Return reported version and an error message without starting a simulation."""
    if path is None:
        return None, None
    try:
        completed = subprocess.run(
            [command, "--version"], text=True, capture_output=True, timeout=30, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    output = completed.stdout + completed.stderr
    match = re.search(r"GROMACS\s+version:\s*([^\s]+)", output, flags=re.IGNORECASE)
    if completed.returncode != 0:
        return None, f"gmx --version exited {completed.returncode}: {output.strip()}"
    return (match.group(1) if match else None), (None if match else "Version line not found in gmx --version output.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gmx-command", default="gmx")
    parser.add_argument("--packmol-command", default="packmol")
    parser.add_argument("--expected-gromacs-version", default="2023.2")
    args = parser.parse_args()
    gmx_path = shutil.which(args.gmx_command)
    packmol_path = shutil.which(args.packmol_command)
    version, version_error = gromacs_version(args.gmx_command, gmx_path)
    if not gmx_path or not packmol_path:
        status = "missing_required_executables"
    elif version_error:
        status = "gromacs_version_check_failed"
    elif version != args.expected_gromacs_version:
        status = "gromacs_version_mismatch"
    else:
        status = "ready_for_run_manifest"
    report = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "expected_gromacs_version": args.expected_gromacs_version,
        "gromacs_command": args.gmx_command,
        "gromacs_path": gmx_path,
        "gromacs_reported_version": version,
        "gromacs_version_error": version_error,
        "packmol_command": args.packmol_command,
        "packmol_path": packmol_path,
        "status": status,
        "next_step": "When status is ready_for_run_manifest, save full gmx --version and GPU/driver evidence in a new run manifest.",
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
