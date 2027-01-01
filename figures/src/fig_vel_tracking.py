"""Fig. 6(a), (b): hardware velocity tracking on dry sand and basalt."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from style import *
import numpy as np
D = json.load(open(HERE + "/data/hardware_vel_tracking.json"))
ORDER = ["PPO-Rigid", "PPO-3D-RFT", "TSL-3D-RFT"]
LABELS = {"PPO-Rigid": "PPO-Rigid", "PPO-3D-RFT": "PPO-3D-RFT", "TSL-3D-RFT": "GM-Loco"}
OFF = {"PPO-Rigid": -0.02, "PPO-3D-RFT": 0.0, "TSL-3D-RFT": 0.02}  # horizontal offset so that the error bars do not overlap
with mpl.rc_context(RC):
    fig = plt.figure(figsize=(WIDTH, 2.75))
    axs = [fig.add_axes([0.075, 0.205, 0.415, 0.52]), fig.add_axes([0.575, 0.205, 0.415, 0.52])]
    for ax, key, title, xt, yt in [(axs[0], "dry_sand", "(a) Velocity tracking (dry sand)", [0.5, 1.0, 1.5, 2.0, 2.5], [1, 2, 3]),
                                   (axs[1], "basalt", "(b) Velocity tracking (basalt)", [0.5, 1.0, 1.5], [0.5, 1.0, 1.5])]:
        for name in ORDER:
            d = D[key].get(name)
            if d is None: continue
            x = np.array(d["x"]) + OFF[name] * (xt[-1] - xt[0]) / 2.0; m = np.array(d["mean"])
            ax.errorbar(x, m, yerr=[m - np.array(d["lo"]), np.array(d["hi"]) - m], color=C[name], marker="o", ms=4.5, lw=1.6,
                        elinewidth=1.3, capsize=3, capthick=1.1, zorder=3)
        ax.set_title(title, pad=5)
        ax.set_xticks(xt); ax.set_yticks(yt)
        ax.set_xlim(xt[0] - 0.06 * (xt[-1] - xt[0]), xt[-1] + 0.06 * (xt[-1] - xt[0]))
        ax.set_xlabel("Commanded velocity (m/s)", labelpad=2)
        ax.grid(**GRID); ax.set_axisbelow(True)
    axs[0].set_ylim(0.25, 3.0); axs[1].set_ylim(0.3, 1.6)
    axs[0].set_ylabel("Average velocity (m/s)", labelpad=3)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], color=C[n], marker="o", ms=4.5, lw=1.6, label=LABELS[n]) for n in ORDER], loc="upper center", ncol=3,
               bbox_to_anchor=(0.53, 1.01), frameon=False, columnspacing=2.2, handlelength=1.8, handletextpad=0.5)
    out = HERE + "/../Results/hardware/hardware_vel_tracking.pdf"
    fig.savefig(out)
