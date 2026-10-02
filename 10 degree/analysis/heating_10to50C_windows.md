# 10 to 50 °C heating-window analysis

The heating ramp is a one-way, nonequilibrium screening experiment: 283.15 to
323.15 K in 20 ns at 2 K/ns, under 1 bar C-rescale NPT. It is not an
equilibrium LCST calculation.

Each 1 K window spans 500 ps. Window `T` uses times `(T - 10) * 500` to
`(T - 9) * 500` ps, for `T = 10` through `49`; the 50 °C endpoint is assessed
from the final saved frame and the independent 50 °C calculation.

For every full window, report mean and frame-to-frame standard deviation of:

1. DEM ester oxygen hydration per oxygen within 0.35 nm.
2. NVP lactam oxygen hydration per oxygen within 0.35 nm.
3. DEM ethyl-carbon interchain contacts within 0.45 nm, normalized per carbon pair.
4. Largest interchain-cluster fraction and its frame occupancy.
5. Per-chain Rg and hydrophobic SASA when the SASA definition has been frozen.
6. Polymer-density variance in a fixed reduced-coordinate grid.

Interpret a narrow concurrent change in hydration, DEM contact density, and
density variance as an onset window to test later with independent fixed-
temperature replicas. Do not treat the ramp alone as an equilibrium transition
temperature.
