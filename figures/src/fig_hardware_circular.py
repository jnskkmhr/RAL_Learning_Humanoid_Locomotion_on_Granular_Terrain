"""Letter figure for R6 Comment 17: circular walking on dry sand on hardware, three contact-model policies.

Left: mean and standard deviation of the three foot metrics (result/statistics/csv/hardware_side_circle.csv of data_1218).
Right: time-lapse per policy, the start frame with the robot pasted in from three later frames of the circle.
       Heads of the people are blurred in the stored images.
Usage: python -I fig_hardware_circular.py <out.pdf>            draw the figure from data/circular_<policy>.jpg
       python -I fig_hardware_circular.py frames <video dir>   rebuild the time-lapse images from the videos (needs ffmpeg)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from style import C, GRID, RC

POLICIES = [("3d", "3D-RFT"), ("heuristic", "Heuristic-RFT"), ("cone", "Cone")]
# (title, ticks, mean and standard deviation per policy in the order of POLICIES)
PANELS = [
    ("Foot\nslippage (m)", [0, 0.08, 0.16], [(0.128, 0.034), (0.123, 0.029), (0.113, 0.041)]),
    ("Foot yaw\n(deg)", [0, 10, 20], [(7.2, 3.4), (11.0, 5.5), (5.4, 2.3)]),
    ("Swing\nclearance (m)", [0, 0.08, 0.16], [(0.123, 0.017), (0.137, 0.015), (0.087, 0.010)]),
]
# data/circular_outlines.json holds, per policy, the start time of the circle [s], the head centres of the people
# in the start frame, and three later poses (video time and robot outline), all in pixels of the 3840 x 2160 video.
TOP, HEIGHT = 576, 1008  # same band of the video as in the lateral walking figure


def frames(videos):
    """Time-lapse as in the lateral figure: the start frame, with the robot alone pasted in from three later frames."""
    import json

    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter

    def grab(key, t):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", f"{videos}/{key}_RFT.mp4", "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout  # fmt: skip
        return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(2160, 3840, 3).copy())

    data = json.load(open(f"{HERE}/data/circular_outlines.json"))
    for key, _ in POLICIES:
        d = data[key]
        base = grab(key, d["start_s"])
        for cx, cy in d["heads"]:  # pixelate, then blur: the face is not recoverable from the stored image
            box = (max(cx - 75, 0), cy - 85, min(cx + 75, 3840), cy + 85)
            patch = base.crop(box).resize((4, 4), Image.BOX).resize((box[2] - box[0], box[3] - box[1]), Image.BILINEAR)
            base.paste(patch.filter(ImageFilter.GaussianBlur(12)), box)
        for pose in d["poses"]:
            frame = grab(key, pose["t_s"])
            mask = Image.new("L", frame.size, 0)
            ImageDraw.Draw(mask).polygon([tuple(p) for p in pose["outline"]], fill=int(0.88 * 255))
            base.paste(frame, (0, 0), mask.filter(ImageFilter.GaussianBlur(1.0)))
        base.crop((0, TOP, 3840, TOP + HEIGHT)).resize((1920, 504), Image.LANCZOS).save(f"{HERE}/data/circular_{key}.jpg", quality=90)


def draw(out):
    plt.rcParams.update(RC)
    fig = plt.figure(figsize=(8.2, 3.95))
    for k, (title, ticks, vals) in enumerate(PANELS):
        ax = fig.add_axes([0.115, 0.70 - 0.325 * k, 0.23, 0.255])
        for i, ((_, name), (m, sd)) in enumerate(zip(POLICIES, vals)):
            ax.bar(i, m, width=0.8, color=C[name], linewidth=0, yerr=sd, error_kw=dict(ecolor="#16213E", elinewidth=1, capsize=2.8, capthick=1))
        ax.set_ylabel(title)
        ax.set_xticks([])
        ax.set_yticks(ticks)
        ax.set_ylim(0, max(ticks[-1] * 1.05, max(m + sd for m, sd in vals) * 1.05))
        ax.grid(axis="y", **GRID)
        ax.set_axisbelow(True)
    fig.align_ylabels()
    import json

    data = json.load(open(f"{HERE}/data/circular_outlines.json"))
    width = 0.585
    height = width * 8.2 / 3.95 * 504 / 1920
    for i, (key, name) in enumerate(POLICIES):
        ax = fig.add_axes([0.41, 0.99 - (i + 1) * height - i * 0.012, width, height])
        ax.imshow(plt.imread(f"{HERE}/data/circular_{key}.jpg"), aspect="auto")
        ax.axis("off")
        heads = [data[key]["start_head"]] + [[sum(x for x, _ in p["outline"]) / len(p["outline"]) / 2, (min(y for _, y in p["outline"]) - TOP) / 2] for p in data[key]["poses"]]
        for n, (x, y) in enumerate(heads):  # order of the poses along the circle
            ax.text(x, y - 14, str(n + 1), ha="center", va="bottom", fontsize=10, color="white",
                    bbox=dict(boxstyle="circle,pad=0.15", facecolor=C[name], edgecolor="white", linewidth=0.6))  # fmt: skip
        ax.legend(handles=[Patch(color=C[name], label=name)], loc="upper right", fontsize=12, framealpha=0.9, edgecolor="none",
                  borderpad=0.25, handlelength=1.0, handletextpad=0.4, borderaxespad=0.25)  # fmt: skip
    fig.savefig(out, dpi=300)
    if out.endswith(".pdf"):
        fig.savefig(out[:-4] + ".png", dpi=110)


if __name__ == "__main__":
    if sys.argv[1] == "frames":
        frames(sys.argv[2])
    else:
        draw(sys.argv[1])
