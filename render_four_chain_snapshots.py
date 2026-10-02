#!/usr/bin/env python3
"""Render comparable chain-coloured 3D snapshots from two final GRO files."""
from pathlib import Path
import matplotlib.pyplot as plt


def read_gro(path: Path):
    lines = path.read_text().splitlines()
    count = int(lines[1]); atoms = []
    for line in lines[2:2 + count]:
        atoms.append((line[10:15].strip(), float(line[20:28]), float(line[28:36]), float(line[36:44])))
    return atoms, [float(x) for x in lines[2 + count].split()[:3]]


def cube(ax, box):
    for i in range(8):
        for bit in (1, 2, 4):
            j = i ^ bit
            if i < j:
                a = [(box[k] if i >> k & 1 else 0) for k in range(3)]
                b = [(box[k] if j >> k & 1 else 0) for k in range(3)]
                ax.plot(*zip(a, b), color="black", lw=.45, alpha=.55)


def panel(ax, path, title):
    atoms, box = read_gro(path); polymer = atoms[:1648]; water = atoms[1648:]
    oxy = [a for a in water if a[0] == "O"]
    ax.scatter([a[1] for a in oxy], [a[2] for a in oxy], [a[3] for a in oxy], s=1, c="#8ab6d6", alpha=.08)
    colors = ["#d73027", "#4575b4", "#1a9850", "#984ea3"]
    for i, color in enumerate(colors):
        chain = polymer[i * 412:(i + 1) * 412]
        ax.scatter([a[1] for a in chain], [a[2] for a in chain], [a[3] for a in chain], s=5, c=color, alpha=.85, label=f"chain {i+1}")
    cube(ax, box); ax.set(xlim=(0, box[0]), ylim=(0, box[1]), zlim=(0, box[2]), title=title)
    ax.set_box_aspect(box); ax.set_xlabel("x / nm"); ax.set_ylabel("y / nm"); ax.set_zlabel("z / nm")


root = Path(__file__).resolve().parent
fig = plt.figure(figsize=(12, 5.5))
panel(fig.add_subplot(121, projection="3d"), Path("/private/tmp/dem_nvp_10C_final.gro"), "10 °C, 4 chains, final frame")
panel(fig.add_subplot(122, projection="3d"), Path("/private/tmp/dem_nvp_50C_final.gro"), "50 °C, 4 chains, final frame")
fig.legend(*fig.axes[0].get_legend_handles_labels(), loc="lower center", ncol=4, frameon=False)
fig.tight_layout(rect=(0, .08, 1, 1)); out = root / "four_chain_10C_50C_final_snapshots.png"; fig.savefig(out, dpi=220)
print(out)
