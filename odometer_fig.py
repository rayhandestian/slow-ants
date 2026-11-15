"""Figure: where a slow ant spends its time."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, LogNorm

from antlib import visits
from slow import gate_ratio, side_factors

try:                                                    # Inter if it is installed where Debian puts it
    for f in ("Inter-Regular", "Inter-SemiBold"):
        font_manager.fontManager.addfont(f"/usr/share/fonts/opentype/inter/{f}.otf")
    plt.rcParams["font.family"] = "Inter"
except OSError:
    pass                                                # otherwise matplotlib's default font

SURFACE, INK, INK2, GRID, SERIES = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6"
RAMP = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7", "#3987e5", "#2a78d6",
        "#256abf", "#1c5cab", "#184f95", "#104281", "#0d366b"]

RULE, STEPS = "RRRRRLL", 3 * 10**9
S = gate_ratio(RULE)                                   # 6
FACTOR = float(S - 1 / S) / 2                           # the conjectured per-row factor, 35/12

arr, x0, y0 = visits(RULE, STEPS, lg=9)
sides = side_factors(arr)
MEASURED = (sides["up"] + sides["down"]) / 2
fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 7.2), dpi=140, facecolor=SURFACE,
                             gridspec_kw={"width_ratios": [1, 1.05], "wspace": 0.16})
fig.subplots_adjust(top=0.80, bottom=0.12, left=0.04, right=0.97)

# --- left: visits per cell, one hue, log scale
cmap = LinearSegmentedColormap.from_list("seq", RAMP)
cmap.set_bad(SURFACE)
img = np.ma.masked_equal(arr.astype(float), 0)
h, w = arr.shape
mesh = ax.pcolormesh(np.arange(w + 1) + x0 - 0.5, np.arange(h + 1) + y0 - 0.5, img, cmap=cmap,
                     norm=LogNorm(vmin=1, vmax=arr.max()), edgecolors=SURFACE, linewidth=0.6)
ax.set_aspect("equal")
ax.invert_yaxis()
ax.set_facecolor(SURFACE)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(colors=INK2, length=0, labelsize=11)
ax.set_xticks([-10, 0, 10]); ax.set_yticks([-10, 0, 10])
ax.set_xlabel("cells from the starting square", color=INK2, fontsize=12)
cb = fig.colorbar(mesh, ax=ax, orientation="horizontal", fraction=0.035, pad=0.13, aspect=38)
cb.outline.set_visible(False)
cb.ax.tick_params(colors=INK2, length=0, labelsize=11)
cb.set_ticks([1, 1e3, 1e6, 1e9]); cb.set_ticklabels(["once", "a thousand", "a million", "a billion"])

# --- right: total visits per row
rows = arr.sum(1).astype(float)
centre = (rows * np.arange(h)).sum() / rows.sum()          # falls midway between the two busiest rows
dist = np.round(np.abs(np.arange(h) - centre) - 0.5).astype(int)
k = int(rows.argmax())
bx.set_facecolor(SURFACE)
fit = dist >= 1
c = np.exp(np.mean(np.log(rows[fit]) + dist[fit] * np.log(FACTOR)))
dd = np.arange(0, dist.max() + 1)
bx.plot(dd, c * FACTOR ** (-dd.astype(float)), color=INK2, linewidth=1.2, linestyle=(0, (4, 3)), zorder=1)
bx.scatter(dist, rows, s=70, color=SERIES, edgecolors=SURFACE, linewidths=2, zorder=3)
bx.set_yscale("log")
bx.set_ylim(0.5, rows.max() * 4)
for s in ("top", "right", "left"):
    bx.spines[s].set_visible(False)
bx.spines["bottom"].set_color(GRID)
bx.grid(axis="y", color=GRID, linewidth=0.8)
bx.set_axisbelow(True)
bx.tick_params(colors=INK2, length=0, labelsize=11)
bx.set_yticks([1, 1e3, 1e6, 1e9]); bx.set_yticklabels(["1", "a thousand", "a million", "a billion"])
bx.minorticks_off()
bx.set_xticks([0, 5, 10, 15])
bx.set_xlabel("rows away from the two busiest rows", color=INK2, fontsize=12)
fig.text(0.04, 0.86, "How often the ant has stood on each cell", color=INK, fontsize=15, fontweight="semibold")
fig.text(0.53, 0.86, f"Each row outward is visited {MEASURED:.2f} times less often", color=INK, fontsize=15, fontweight="semibold")
bx.annotate("measured: rows above and below\nthe centre fall on the same dots", (dist[k + 5], rows[k + 5]), xytext=(26, 30), textcoords="offset points",
            color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))
bx.annotate(f"dashed: the conjectured factor,\n(s \u2212 1/s) / 2 = {(S - 1 / S) / 2} with s = {S}", (dd[13], c * FACTOR ** (-13.0)), xytext=(-262, -58), textcoords="offset points",
            color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="-", color=INK2, linewidth=0.8))

fig.text(0.04, 0.94, f"Ant {RULE} after three billion steps", color=INK, fontsize=20, fontweight="semibold")
fig.savefig("figures/odometer.png", facecolor=SURFACE)
print(f"box {arr.shape[1]}x{arr.shape[0]}; measured per-row factor up {sides['up']:.4f}, down {sides['down']:.4f}; conjectured {FACTOR:.4f}")
