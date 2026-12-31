"""Letter figure for R6 Comment 18: swing height of the student against the terrain estimate given to it.

One line per ground under the robot (MPM bed: rigid ground, then layers of 2400, 1800 and 1200 kg/m^3).
Values in cm, swing peak above the stance foot, one trial per given estimate.
Usage: python -I fig_latent_intervention.py <out.pdf>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from style import GRID, RC

OUT = sys.argv[1]
ESTIMATES = ["Rigid\nground", "2400", "1800", "1200"]  # ground whose decoded estimate is given to the policy
# SWING[ground under the robot] = swing height for each given estimate, in the order of ESTIMATES
SWING = {
    "Rigid ground": [11.0, 12.0, 13.0, 13.9],
    "2400 kg/m$^3$": [12.1, 14.2, 15.1, 19.6],
    "1800 kg/m$^3$": [12.2, 13.5, 15.0, 23.9],
    "1200 kg/m$^3$": [11.9, 12.4, 13.0, 24.6],
}
COLORS = ["#0072B2", "#E69F00", "#009E73", "#CC79A7"]  # Okabe-Ito colors, distinct under color-vision deficiency
MARKERS = ["o", "s", "^", "D"]

plt.rcParams.update(RC)
fig, ax = plt.subplots(figsize=(6.4, 3.3))
x = range(len(ESTIMATES))
for (ground, vals), color, marker in zip(SWING.items(), COLORS, MARKERS):
    ax.plot(x, vals, color=color, marker=marker, ms=6, mec="white", mew=0.8, label=ground, zorder=3)
ax.set_xticks(list(x), ESTIMATES)
ax.set_xlim(-0.3, 3.3)
ax.set_ylim(0, 27)
ax.set_yticks([0, 5, 10, 15, 20, 25])
ax.set_xlabel("Terrain estimate given to the policy\n(value decoded on this ground, kg/m$^3$)")
ax.set_ylabel("Swing height above\nthe stance foot (cm)")
ax.grid(axis="y", **GRID)
ax.set_axisbelow(True)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.annotate("", xy=(3.15, 2.2), xytext=(-0.15, 2.2), arrowprops=dict(arrowstyle="->", color="#555555", lw=1.0))
ax.text(1.5, 3.0, "softer estimate", ha="center", va="bottom", color="#555555", fontsize=12)
ax.legend(title="Ground under the robot", loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False, title_fontsize=13)
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
