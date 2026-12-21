"""Recover the data of the hardware velocity-tracking plots from the submitted PDFs (no source data is available).
Usage: pdftocairo -svg <pdf> <svg> for both files, then run this script from the repository root."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from svgx import read
SER = {"rgb(3.137207%, 50.979614%, 31.764221%)": "PPO-Rigid", "rgb(9.803772%, 39.607239%, 73.332214%)": "PPO-3D-RFT", "rgb(1.960754%, 14.117432%, 26.66626%)": "TSL-3D-RFT"}
def one(svg, xt, yt):
    """xt, yt: {pixel: value} of two ticks per axis."""
    (xa, va), (xb, vb) = sorted(xt.items()); fx = lambda x: va + (x - xa) * (vb - va) / (xb - xa)
    (ya, wa), (yb, wb) = sorted(yt.items()); fy = lambda y: wa + (y - ya) * (wb - wa) / (yb - ya)
    out = {}
    for o in read(svg):
        if o["kind"] != "path" or o["stroke"] not in SER: continue
        a = o["xy"]; name = SER[o["stroke"]]
        if a[:, 1].max() < 50: continue  # legend
        d = out.setdefault(name, {"x": [], "mean": [], "lo": {}, "hi": {}})
        if o["lw"] == 1.5 and len(a) > 2 and o["fill"] == "none":
            d["x"] = [round(fx(x), 3) for x in a[:, 0]]; d["mean"] = [round(fy(y), 4) for y in a[:, 1]]
        elif o["lw"] == 1.5 and len(a) == 2 and abs(a[0, 0] - a[1, 0]) < 1e-6:
            x = round(fx(a[0, 0]), 3); d["lo"][x] = round(fy(a[:, 1].max()), 4); d["hi"][x] = round(fy(a[:, 1].min()), 4)
    for name, d in out.items():
        d["lo"] = [d["lo"][x] for x in d["x"]]; d["hi"] = [d["hi"][x] for x in d["x"]]
    return out
S = sys.argv[1]
data = {"dry_sand": one(S + "/beach_volleyball_vel_tracking.svg", {51.1: 0.5, 319.8: 2.5}, {136.7: 1.0, 54.6: 3.0}),
        "basalt": one(S + "/basalt_vel_tracking.svg", {62.1: 0.5, 323.7: 1.5}, {149.5: 0.5, 60.8: 1.5})}
json.dump(data, open(HERE + "/data/hardware_vel_tracking.json", "w"), indent=1)
for k, v in data.items():
    for n, d in v.items(): print(k, n, d)
