"""Fig. 8 (MPM simulation) and Fig. 9 (hardware): terrain transition, drawn in one style.
Shared conventions: pictures with a white label box, time plots stacked on one time axis in the order stiffness, clearance, (torque),
the interval on soft terrain shaded, TSL-3D-RFT in navy and PPO-3D-RFT in blue, one legend above the clearance plot."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from style import *
import numpy as np
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe
from matplotlib.font_manager import FontProperties
ICON = FontProperties(fname="/usr/share/fonts/truetype/ancient-scripts/Symbola_hint.ttf")
D = json.load(open(HERE + "/data/terrain_transition.json"))
TSL, PPO = "TSL-3D-RFT", "PPO-3D-RFT"
BOX = dict(boxstyle="square,pad=0.25", fc="white", ec="black", lw=0.8)
LW = 1.5
def picture(ax, img, label):
    ax.imshow(img); ax.set_axis_off()
    ax.text(0.02, 0.975, label, transform=ax.transAxes, ha="left", va="top", bbox=BOX, fontsize=15)
def timeplot(ax, ylabel, yticks, ylim, xlim, xticks, bands, last):
    for (t0, t1, name) in bands:
        ax.axvspan(t0, t1, color=BAND, lw=0, zorder=0)
        if name: ax.text((t0 + t1) / 2, 0.97, name, transform=ax.get_xaxis_transform(), ha="center", va="top", color="#8B1A1A", fontsize=14.5)
    for t in sorted({b[0] for b in bands} | {b[1] for b in bands}):
        ax.axvline(t, color="#B55A5A", lw=0.7, zorder=1)
    ax.set_xlim(*xlim); ax.set_xticks(xticks); ax.set_ylim(*ylim); ax.set_yticks(yticks)
    ax.set_ylabel(ylabel, labelpad=3)
    if last: ax.set_xlabel("Time (s)", labelpad=1)
    else: ax.set_xticklabels([])
def legend(ax, y=1.0, cs=2.0, hl=1.8):
    ax.legend(handles=[Line2D([], [], color=C[TSL], lw=LW, label=TSL), Line2D([], [], color=C[PPO], lw=LW, label=PPO)], loc="lower center", bbox_to_anchor=(0.5, y),
              ncol=2, frameon=False, columnspacing=cs, handlelength=hl, handletextpad=0.4, borderaxespad=0.15)

BIG = dict(RC, **{"font.size": 15, "axes.labelsize": 15, "xtick.labelsize": 14, "ytick.labelsize": 14, "legend.fontsize": 14.5})  # these two figures have little text, so it is set larger
with mpl.rc_context(BIG):
    # ---------------- Fig. 8: MPM simulation ----------------
    s = D["sim"]; b = s["layer_boundaries_s"]
    bands = [(b[0], b[1], "a"), (b[1], b[2], "b"), (b[2], b[3], "c")]
    fig = plt.figure(figsize=(WIDTH, 3.3))
    imgs = [plt.imread(HERE + "/data/terrain_transition_sim_layer_%s.png" % k) for k in "abc"]
    h = min(i.shape[0] for i in imgs); w = min(i.shape[1] for i in imgs)
    iw = 0.172; ih = iw * WIDTH * h / w / 3.3
    for k, (im, lab) in enumerate(zip(imgs, "abc")):
        ax = fig.add_axes([0.002 + k * (iw + 0.003), 0.5 - ih / 2, iw, ih]); picture(ax, im[:h, :w], lab)
    x0, pw = 0.655, 0.335
    ax1 = fig.add_axes([x0, 0.615, pw, 0.335]); ax2 = fig.add_axes([x0, 0.155, pw, 0.335])
    timeplot(ax1, "Stiffness $\\eta$", [0, 0.3, 0.6, 0.9], (0, 1.08), (0.1, 6.1), range(1, 7), bands, False)
    ax1.plot(s["stiffness_TSL"]["t"], s["stiffness_TSL"]["y"], color=C[TSL], lw=LW)
    timeplot(ax2, "Clearance (m)", [0, 0.04, 0.08, 0.12, 0.16], (-0.008, 0.185), (0.1, 6.1), range(1, 7), bands, True)
    ax2.plot(s["clearance_PPO"]["t"], s["clearance_PPO"]["y"], color=C[PPO], lw=LW)
    ax2.plot(s["clearance_TSL"]["t"], s["clearance_TSL"]["y"], color=C[TSL], lw=LW)
    legend(ax2, cs=0.7, hl=1.0)
    fig.align_ylabels([ax1, ax2])
    fig.savefig(HERE + "/../Results/simulation/sim_terrain_transition_v2.pdf"); fig.savefig("/tmp/claude-353763860/s/553972618539/scratchpad/figs/new_sim.png", dpi=110)
    plt.close(fig)

    # ---------------- Fig. 9: hardware ----------------
    hw = D["hardware"]; t0, t1 = hw["soft_patch_s"]; bands = [(t0, t1, "")]
    H = 6.45; fig = plt.figure(figsize=(WIDTH, H))
    # pictures: cropped to the same aspect ratio; the crop removes the faces of the people from the embedded pixels
    def crop(im, top, bottom, left, right):
        hh, ww = im.shape[:2]; return im[int(top * hh):int(bottom * hh), int(left * ww):int(right * ww)]
    a = plt.imread(HERE + "/data/terrain_transition_hw_tsl.png")
    p = crop(plt.imread(HERE + "/data/terrain_transition_hw_ppo.png"), 0.12, 1.0, 0.0, 0.915)
    iw = 0.4975; aspect = 0.54
    ih = iw * WIDTH * aspect / H
    def fit(im):  # centre crop to the common aspect ratio (height / width)
        hh, ww = im.shape[:2]
        if hh / ww > aspect:
            n = int(ww * aspect); return im[hh - n:, :]
        n = int(hh / aspect); o = (ww - n) // 2; return im[:, o:o + n]
    for k, (im, lab, note, ok) in enumerate([(fit(a), TSL, "High foot clearance", True), (fit(p), PPO, "Foot dragging", False)]):
        ax = fig.add_axes([k * (iw + 0.005), 1 - ih, iw, ih]); picture(ax, im, lab)
        col = "#1E8A3E" if ok else "#CC2229"
        # thumb icon (Symbola font) in green or red, then the note; a white outline keeps both readable on the photo
        xi = 0.30 if ok else 0.36
        ax.text(xi, 0.075, "\U0001F44D" if ok else "\U0001F44E", transform=ax.transAxes, ha="right", va="center", fontsize=30, color=col,
                fontproperties=ICON, path_effects=[pe.Stroke(linewidth=4.5, foreground="white"), pe.Stroke(linewidth=1.1, foreground=col), pe.Normal()])
        ax.text(xi + 0.02, 0.075, note, transform=ax.transAxes, ha="left", va="center", fontsize=16, color="black",
                path_effects=[pe.withStroke(linewidth=3, foreground="white")])
    x0, pw = 0.108, 0.882; ph = 0.152; gap = 0.042
    ph = 0.148; y3 = 0.083; y2 = y3 + ph + gap; y1 = y2 + ph + gap + 0.047
    ax1 = fig.add_axes([x0, y1, pw, ph]); ax2 = fig.add_axes([x0, y2, pw, ph]); ax3 = fig.add_axes([x0, y3, pw, ph])
    xl, xt = (-0.2, 7.2), range(0, 8)
    timeplot(ax1, "Stiffness $\\eta$", [0.2, 0.6, 1.0], (0.15, 1.08), xl, xt, bands, False)
    ax1.plot(hw["stiffness_TSL"]["t"], hw["stiffness_TSL"]["y"], color=C[TSL], lw=LW)
    timeplot(ax2, "Clearance (m)", [0, 0.08, 0.16], (-0.025, 0.18), xl, xt, bands, False)
    ax2.plot(hw["clearance_PPO"]["t"], hw["clearance_PPO"]["y"], color=C[PPO], lw=LW)
    ax2.plot(hw["clearance_TSL"]["t"], hw["clearance_TSL"]["y"], color=C[TSL], lw=LW)
    timeplot(ax3, "Torque (Nm)", [80, 240, 400], (35, 410), xl, xt, bands, True)
    ax3.plot(hw["torque_PPO"]["t"], hw["torque_PPO"]["y"], color=C[PPO], lw=LW)
    ax3.plot(hw["torque_TSL"]["t"], hw["torque_TSL"]["y"], color=C[TSL], lw=LW)
    legend(ax2)
    fig.align_ylabels([ax1, ax2, ax3])
    fig.savefig(HERE + "/../Results/hardware/terrain_transition_v3.pdf", dpi=300); fig.savefig("/tmp/claude-353763860/s/553972618539/scratchpad/figs/new_hw.png", dpi=110)
