"""Letter Fig. R1: vertical GRF during the jump, MPM (bed at rest, first run) against 3D-RFT, three materials.

Data: recordings of ~/ral26/IsaacLab/ppo_ckpt/osmo_results (MPM beds on a regular lattice: jumplat0-1, jumplat-1,
jumplat2-1; 3D-RFT ground: jump-b1-1), read with ppo_ckpt/eval_scripts/jump_analysis.py.
Usage: python -I fig_jump_grf.py <out.pdf>
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/jkamohara/ral26/IsaacLab/ppo_ckpt/eval_scripts")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import jump_analysis as JA
from style import C

R = JA.R
OUT = sys.argv[1]
SANDS = [("Basalt", "Basalt", "jumplat0-1"), ("Beach", "Sand", "jumplat-1"), ("PoppyCP", "Poppy seed (closely packed)", "jumplat-1")]


def mpm(batch, key):
    return JA.load_file(f"{R}/{batch}/jump_mpm_lattice-{key.lower()}/jump_jump_mpm_lattice_{key}.npz")[0]


def rft(key):
    return JA.load_file(f"{R}/jump-b1-1/jump_rft-{key.lower()}/results/jump_jump_rft_{key}.npz")[0]


PUSH_S, LAND_S = 0.6, 0.6  # shown time before take-off and after touchdown [s]
P_TAKEOFF, P_TOUCHDOWN = 0.4, 0.6  # jump phase at take-off and at touchdown


def phase(row):
    """Jump phase of each sample: 0 to 0.4 push-off (0.6 s), 0.4 to 0.6 flight (scaled to its own duration), 0.6 to 1 landing (0.6 s)."""
    t, fl = row["curve_t"], row["flight_s"]
    return np.where(t < 0, P_TAKEOFF * (1 + t / PUSH_S),
                    np.where(t < fl, P_TAKEOFF + (P_TOUCHDOWN - P_TAKEOFF) * t / fl, P_TOUCHDOWN + (1 - P_TOUCHDOWN) * (t - fl) / LAND_S))


plt.rcParams.update({"font.size": 8, "font.family": "STIXGeneral", "mathtext.fontset": "stix", "axes.linewidth": 0.6, "pdf.fonttype": 42})
fig, axes = plt.subplots(1, 3, figsize=(7.1, 2.05), sharey=True)
for ax, (key, name, first) in zip(axes, SANDS):
    r, m1 = rft(key), mpm(first, key)
    for tag, row in (("3D-RFT", r), ("MPM", m1)):
        print(f"{name:28s} {tag:7s} land peak {row['land_peak_bw'] * row['weight_n']:6.0f} N  push peak {row['push_peak_bw'] * row['weight_n']:5.0f} N  flight {row['flight_s']:.2f} s")
    ax.axvspan(P_TAKEOFF, P_TOUCHDOWN, color="#eeeeee", lw=0)
    ax.plot(phase(m1), m1["curve_fz"] * m1["weight_n"], color=C["MPM"], lw=1.0, label="MPM")
    ax.plot(phase(r), r["curve_fz"] * r["weight_n"], color=C["3D-RFT"], lw=1.0, label="3D-RFT")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 2300)
    ax.set_yticks([0, 500, 1000, 1500, 2000])
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_title(name, fontsize=8, pad=3)
    ax.set_xlabel("Jump phase")
    ax.grid(alpha=0.25, lw=0.4)
    ax.tick_params(width=0.6, length=2.5)
    for x, lab in ((0.2, "push-off"), (0.5, "flight"), (0.8, "landing")):
        ax.text(x, 2230, lab, ha="center", va="top", fontsize=6.5, color="#555555")
axes[0].set_ylabel("Vertical GRF (N)")
axes[0].legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.9), handlelength=2.0, fontsize=7)
fig.tight_layout(pad=0.3, w_pad=0.8)
fig.savefig(OUT)
fig.savefig(OUT.replace(".pdf", ".png"), dpi=170)
print("saved", OUT)
