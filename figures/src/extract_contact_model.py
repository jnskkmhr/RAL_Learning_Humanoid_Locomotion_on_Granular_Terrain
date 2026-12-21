"""Recover the data of the contact model figure (contact_model_comparison_v5.pdf) from its vector content.
Usage: pdftocairo -svg <pdf> <svg>; pdfimages -png <pdf> <prefix>; python extract_contact_model.py <svg> <prefix-000.png>"""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from svgx import read
COL = {"rgb(23.136902%, 47.058105%, 84.70459%)": "3D-RFT", "rgb(22.744751%, 65.097046%, 47.842407%)": "Heuristic-RFT",
       "rgb(90.979004%, 52.940369%, 18.431091%)": "Cone", "rgb(8.627319%, 12.940979%, 24.313354%)": "MPM"}
lin = lambda p0, v0, p1, v1: (lambda p: v0 + (p - p0) * (v1 - v0) / (p1 - p0))
AX = {  # name: (x0, x1, ytop, ybottom, fx, fy)
    "tangential": (73.7, 285.1, 25.9, 130.6, lin(80.3, -75, 278.5, 75), lin(118.2, -1000, 55.8, 0)),
    "vertical": (369.6, 581.0, 25.9, 130.6, lin(376.2, -75, 574.3, 75), lin(109.3, 0, 31.7, 4000)),
    "distance": (73.7, 285.1, 206.0, 310.7, lin(73.7, 0.1, 285.1, 0.5), lin(310.7, 0.1, 206.0, 0.5)),
    "sinkage": (369.6, 581.0, 206.0, 310.7, lin(369.6, 0, 532.2, 20), lin(310.7, 0, 230.2, 20)),
}
def which(p):
    for k, (x0, x1, y0, y1, fx, fy) in AX.items():
        if x0 - 1 <= p[0] <= x1 + 1 and y0 - 1 <= p[1] <= y1 + 1: return k
out = {k: {} for k in AX}
for o in read(sys.argv[1]):
    if o["kind"] != "path": continue
    name = COL.get(o["stroke"]) or COL.get(o["fill"])
    a = o["xy"]
    if name is None or len(a) < 6: continue
    k = which(a.mean(0))
    if k is None: continue
    fx, fy = AX[k][4], AX[k][5]
    if o["fill"] == "none" and o["lw"] == 1.8:  # curve of panel (a)
        out[k][name] = {"angle_deg": [round(float(fx(x)), 2) for x in a[:, 0]], "force_N": [round(float(fy(y)), 1) for y in a[:, 1]]}
    elif o["fill"] != "none" and k in ("distance", "sinkage"):  # scatter marker of panel (b): centre of its outline
        c = (a.min(0) + a.max(0)) / 2
        d = out[k].setdefault(name, {"reference": [], "predicted": []})
        d["reference"].append(round(float(fx(c[0])), 4)); d["predicted"].append(round(float(fy(c[1])), 4))
fx, fy = AX["vertical"][4], AX["vertical"][5]
out["inset"] = {"marked_angle_deg": round(float(fx(514.95)), 2), "marked_force_N": round(float(fy(88.45)), 1)}
json.dump(out, open(HERE + "/data/contact_model_comparison.json", "w"), indent=1)
shutil.copy(sys.argv[2], HERE + "/data/contact_model_inset.png")
for k in AX:
    for n, d in out[k].items(): print(k, n, {kk: len(v) for kk, v in d.items()})
for n in ("3D-RFT", "Heuristic-RFT", "Cone"):
    for k in ("distance", "sinkage"):
        d = out[k][n]; print(k, n, "r = %.2f" % np.corrcoef(d["reference"], d["predicted"])[0, 1])
print(out["inset"], out["vertical"]["MPM"]["angle_deg"][:4])
