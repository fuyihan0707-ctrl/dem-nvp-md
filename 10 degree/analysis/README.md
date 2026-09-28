# Analysis contract for the 10 °C DEM-NVP pilot

Author: Codex. Created / last updated: 2026-09-22.

Use the same topology-derived atom mapping, radial cutoff definitions, contact definition, trajectory sampling, and block-averaging method as the 50 °C project. This prevents a change in analysis convention from being mistaken for a temperature effect.

| Output | Required comparison |
| --- | --- |
| DEM ester carbonyl hydration | Per oxygen and per repeat pair, 10 °C versus 50 °C |
| NVP lactam hydration | Per carbonyl oxygen and per repeat pair |
| Chain Rg and polymer SASA | Per-chain distributions and time blocks |
| DEM-DEM, DEM-NVP, NVP-NVP contacts | Interchain contacts only |
| Largest-cluster fraction | Largest chain count divided by four |

The 10 °C output is a hydrated-state reference. Do not infer a phase boundary, cloud point, or scattering domain size from this 3.2 nm box.

