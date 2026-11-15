"""Schematic: an ant circling a corner, and a cell acting as a gate to the next corner."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

try:                                                    # Inter if it is installed where Debian puts it
    for f in ("Inter-Regular", "Inter-SemiBold"):
        font_manager.fontManager.addfont(f"/usr/share/fonts/opentype/inter/{f}.otf")
    plt.rcParams["font.family"] = "Inter"
except OSError:
    pass                                                # otherwise matplotlib's default font

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#d9d8d3"
STAY, CROSS = "#2a78d6", "#eb6834"
H, W = (3.0, 3.0), (4.0, 4.0)


def arc(ax, centre, a0, a1, colour, lw=3.0, ls="-", head=True, z=3):
    """Arc of radius 1/2 from angle a0 to a1 (degrees, anticlockwise positive), with an arrowhead at the end."""
    t = np.radians(np.linspace(a0, a1, 60))
    x, y = centre[0] + 0.5 * np.cos(t), centre[1] + 0.5 * np.sin(t)
    ax.plot(x, y, color=colour, linewidth=lw, linestyle=ls, solid_capstyle="round", zorder=z)
    if head:
        ax.annotate("", xy=(x[-1], y[-1]), xytext=(x[-4], y[-4]), zorder=z + 1,
                    arrowprops=dict(arrowstyle="-|>", color=colour, linewidth=lw, mutation_scale=20))


def panel(ax, title):
    ax.set_facecolor(SURFACE)
    ax.set_xlim(1.0, 6.0); ax.set_ylim(1.0, 6.0); ax.set_aspect("equal"); ax.axis("off")
    for k in range(1, 7):
        ax.plot([k, k], [1, 6], color=GRID, linewidth=1.0, zorder=1)
        ax.plot([1, 6], [k, k], color=GRID, linewidth=1.0, zorder=1)
    ax.add_patch(Rectangle((3, 3), 1, 1, facecolor="#f3ecd9", edgecolor="none", zorder=0))
    for x in range(1, 7):
        for y in range(1, 7):
            if (x + y) % 2 == 0:
                ax.plot(x, y, "o", color=INK2, markersize=4.5, zorder=2)
    ax.plot(*H, "o", color=INK, markersize=9, zorder=6)
    ax.set_title(title, loc="left", color=INK, fontsize=15, fontweight="semibold", pad=12)
    ax.text(H[0] - 0.12, H[1] - 0.14, "home corner", color=INK, fontsize=11.5, ha="right", va="top", zorder=7,
            bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5))
    ax.text(3.5, 3.5, "gate", color=INK2, fontsize=11.5, ha="center", va="center", zorder=2)


fig, (a, b) = plt.subplots(1, 2, figsize=(13.5, 6.9), dpi=140, facecolor=SURFACE)
fig.subplots_adjust(left=0.03, right=0.97, top=0.86, bottom=0.10, wspace=0.08)

panel(a, "Gate shut (the cell is on an R): round and round")
arc(a, H, 90, -265, STAY)                                    # clockwise all the way round the home corner
a.text(1.25, 1.45, "Four right turns bring the ant back to where it was.\nEvery cell it crosses moves one colour on.",
       color=INK2, fontsize=11.5, va="top", zorder=8, bbox=dict(facecolor=SURFACE, edgecolor="none", pad=3))

panel(b, "Gate open (the cell's two L's): out, one lap, back")
arc(b, H, 0, -270, STAY)                         # home circle, from its east point round to its north point
arc(b, (3, 4), -90, 0, CROSS)                                # first L: left turn inside the gate cell
arc(b, W, 180, -90, STAY, head=False)                        # one lap round the next corner out
arc(b, (4, 3), 90, 180, CROSS)                               # second L: left turn again, back onto the home circle
b.plot(*W, "o", color=INK, markersize=9, zorder=6)
b.text(W[0] + 0.14, W[1] + 0.16, "next corner out", color=INK, fontsize=11.5, ha="left", va="bottom", zorder=7,
       bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5))
b.annotate("out, on the first L", (3.18, 3.86), xytext=(1.25, 5.2), color=INK, fontsize=11.5,
           arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))
b.annotate("back, on the second L", (3.86, 3.2), xytext=(4.45, 2.2), color=INK, fontsize=11.5,
           arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))
b.text(1.25, 1.45, "The lap moves the next corner's other three gates one colour on:\nthey tick once for each time this gate rolls over.",
       color=INK2, fontsize=11.5, va="top", zorder=8, bbox=dict(facecolor=SURFACE, edgecolor="none", pad=3))

fig.text(0.03, 0.945, "A cell is a gate between two corners", color=INK, fontsize=19, fontweight="semibold")
fig.text(0.03, 0.035, "Dots mark the corners an ant can circle: every other corner of the grid. Blue: right turns. Orange: left turns.",
         color=INK2, fontsize=11.5)
fig.savefig("figures/gates.png", facecolor=SURFACE)
