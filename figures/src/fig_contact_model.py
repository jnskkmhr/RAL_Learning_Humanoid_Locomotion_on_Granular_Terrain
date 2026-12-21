"""Fig. 4: contact models against MPM, (a) buried cube, (b) dropped box."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from style import *
import numpy as np
from matplotlib.lines import Line2D
D = json.load(open(HERE + "/data/contact_model_comparison.json"))
MODELS = ["3D-RFT", "Heuristic-RFT", "Cone"]
with mpl.rc_context(RC):
    fig = plt.figure(figsize=(WIDTH, 4.8))
    L, W, G = 0.098, 0.383, 0.112          # left margin, axes width, horizontal gap
    Ha, Hb = 0.302, 0.302                  # axes heights
    ya, yb = 0.63, 0.19                  # bottoms of the two rows
    axa = [fig.add_axes([L, ya, W, Ha]), fig.add_axes([L + W + G, ya, W, Ha])]
    axb = [fig.add_axes([L, yb, W, Hb]), fig.add_axes([L + W + G, yb, W, Hb])]
    # (a) force against direction of motion
    for ax, key, lab, yt in [(axa[0], "tangential", "Tangential Force (N)", [-1000, -500, 0]), (axa[1], "vertical", "Vertical Force (N)", [0, 2000, 4000])]:
        ax.axhline(0, color="#cccccc", lw=0.6, zorder=0)
        for n in ["Heuristic-RFT", "Cone", "3D-RFT"]:
            ax.plot(D[key][n]["angle_deg"], D[key][n]["force_N"], color=C[n], lw=1.8)
        ax.plot(D[key]["MPM"]["angle_deg"], D[key]["MPM"]["force_N"], color=C["MPM"], lw=1.8, marker="o", ms=4)
        ax.set_xlim(-80, 80); ax.set_xticks([-75, -37.5, 0, 37.5, 75]); ax.set_xticklabels(["$-75$\nup", "", "0", "", "75\ndown"], linespacing=0.95)
        ax.set_yticks(yt); ax.set_ylabel(lab, labelpad=2)
        ax.set_xlabel("Velocity Direction (deg)", labelpad=-13)
    axa[0].set_ylim(-1200, 480); axa[1].set_ylim(-1090, 4300)
    # inset: cube in the MPM simulation at the marked direction
    ins = axa[1].inset_axes([0.025, 0.47, 0.465, 0.5])
    ins.imshow(plt.imread(HERE + "/data/contact_model_inset.png")); ins.set_xticks([]); ins.set_yticks([])
    for s in ins.spines.values(): s.set_color("#555555"); s.set_linewidth(0.6)
    mx, my = D["inset"]["marked_angle_deg"], D["inset"]["marked_force_N"]
    axa[1].plot([mx], [my], marker="o", ms=9, mfc="none", mec=C["MPM"], mew=1.0)
    axa[1].annotate("", xy=(mx - 4, my + 120), xytext=(0.49, 0.6), textcoords="axes fraction", arrowprops=dict(arrowstyle="-|>", color="#333333", lw=0.9, shrinkA=0, shrinkB=0))
    # (b) dropped box against MPM
    for ax, key, lim, ticks, unit, what in [(axb[0], "distance", (0.1, 0.5), [0.1, 0.2, 0.3, 0.4, 0.5], "m", "Horizontal\nDistance"), (axb[1], "sinkage", (0, 26), [0, 10, 20], "cm", "\nSinkage")]:
        ax.plot(lim, lim, color=C["MPM"], lw=1.2, ls=(0, (4, 3)))
        for n in ["Cone", "Heuristic-RFT", "3D-RFT"]:
            ax.scatter(D[key][n]["reference"], D[key][n]["predicted"], s=13, color=C[n], linewidths=0, zorder=3)
        ax.set_xlim(*lim); ax.set_ylim(*lim); ax.set_xticks(ticks); ax.set_yticks(ticks)
        ax.set_ylabel("Predicted%s%s (%s)" % ("" if what.startswith("\n") else " ", what, unit), labelpad=2, linespacing=0.95)
        ax.set_xlabel("Reference %s in MPM (%s)" % (what.replace("\n", " ").strip(), unit), labelpad=2)
        r = {n: np.corrcoef(D[key][n]["reference"], D[key][n]["predicted"])[0, 1] for n in MODELS}
        x0, y0, ha = (0.98, 0.47, "right") if key == "distance" else (0.04, 0.95, "left")
        ax.text(x0, y0, "Correlation coefficient", transform=ax.transAxes, ha=ha, va="top", fontsize=12)
        for i, n in enumerate(MODELS):
            ax.text(x0, y0 - 0.112 * (i + 1), "$r = %.2f$" % r[n], transform=ax.transAxes, ha=ha, va="top", fontsize=12, color=C[n])
        ax.text(0.8, 0.985, "$y = x$", transform=ax.transAxes, ha="center", va="top", fontsize=12, color=C["MPM"])
    fig.text(0.5, ya + Ha + 0.01, "(a) GRF comparison", ha="center", va="bottom")
    fig.text(0.5, yb + Hb + 0.01, "(b) Intrusion comparison", ha="center", va="bottom")
    h = [Line2D([], [], color=C[n], lw=2.2, marker="o", ms=5, label=n) for n in MODELS + ["MPM"]]
    fig.legend(handles=h, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.008), frameon=True, fancybox=True, edgecolor="#bbbbbb", columnspacing=1.6, handlelength=1.7, handletextpad=0.5, borderpad=0.3)
    fig.savefig(HERE + "/../Results/simulation/contact_model_comparison_v6.pdf")
    fig.savefig("/tmp/claude-353763860/s/553972618539/scratchpad/figs/new_cm.png", dpi=110)
