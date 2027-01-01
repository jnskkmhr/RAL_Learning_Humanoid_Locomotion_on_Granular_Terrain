"""Common style of the redrawn paper figures (same as Fig. 6(c): STIX fonts, 8.2 in wide for one column)."""
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

WIDTH = 8.2  # inches; the figure is scaled to the column width (3.5 in) in the paper
RC = {
    "font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 13,
    "axes.titlesize": 13, "axes.labelsize": 13, "xtick.labelsize": 12.5, "ytick.labelsize": 12.5, "legend.fontsize": 13,
    "axes.linewidth": 0.8, "lines.linewidth": 1.6, "pdf.fonttype": 42,
    "xtick.major.size": 3, "ytick.major.size": 3, "xtick.major.pad": 3, "ytick.major.pad": 3,
}
C = {"3D-RFT": "#3B78D8", "Heuristic-RFT": "#3AA67A", "Cone": "#E8872F", "MPM": "#16213E",
     "PPO-Rigid": "#8A8F98", "PPO-3D-RFT": "#3B78D8", "TSL-3D-RFT": "#16213E", "GM-Loco": "#16213E"}
GRID = dict(color="#cccccc", lw=0.5)
BAND = "#E9C9C9"  # shading of the soft-terrain interval
