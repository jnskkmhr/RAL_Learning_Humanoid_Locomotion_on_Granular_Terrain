"""Recover the curves of the two terrain-transition figures from the submitted PDFs.
Usage: pdftocairo -svg for both PDFs, pdfimages -png for the pictures, then python extract_terrain_transition.py <dir with svg and png>"""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from svgx import read
S = sys.argv[1]
lin = lambda p0, v0, p1, v1: (lambda p: v0 + (p - p0) * (v1 - v0) / (p1 - p0))
NAVY, BLUE, GREEN = "rgb(1.96", "rgb(23.5", "rgb(6.27"
def curves(svg, specs):
    """specs: name -> (colour prefix, minimum number of points, bbox test, fx, fy)"""
    out = {}
    for o in read(svg):
        if o["kind"] != "path" or o["fill"] != "none" or len(o["xy"]) < 50: continue
        a = o["xy"]; c = a.mean(0)
        for name, (col, box, fx, fy) in specs.items():
            if o["stroke"].startswith(col) and box[0] <= c[0] <= box[1] and box[2] <= c[1] <= box[3]:
                out[name] = {"t": [round(float(fx(x)), 4) for x in a[:, 0]], "y": [round(float(fy(y)), 5) for y in a[:, 1]]}
    assert set(out) == set(specs), (set(specs) - set(out))
    return out
sim_t1 = lin(814.3, 1, 1142.1, 6); sim_t2 = lin(819.5, 1, 1146.3, 6)
sim = curves(S + "/sim_terrain_transition.svg", {
    "stiffness_TSL": (GREEN, (750, 1154, 12, 172), sim_t1, lin(172.0, 0.0, 35.5, 0.9)),
    "clearance_PPO": (BLUE, (755, 1158, 262, 425), sim_t2, lin(417.5, 0.0, 273.4, 0.16)),
    "clearance_TSL": (NAVY, (755, 1158, 262, 425), sim_t2, lin(417.5, 0.0, 273.4, 0.16))})
sim["layer_boundaries_s"] = [round(float(sim_t2(x)), 3) for x in (811.2, 893.8, 971.2, 1043.3)]
hw_t1 = lin(111.6, 0, 480.9, 7); hw_t2 = lin(604.0, 0, 972.6, 7); hw_t3 = lin(138.0, 0, 952.2, 7)
hw = curves(S + "/terrain_transition_v2.svg", {
    "clearance_TSL": (NAVY, (93, 497, 287, 452), hw_t1, lin(431.4, 0.0, 299.2, 0.16)),
    "clearance_PPO": (BLUE, (93, 497, 287, 452), hw_t1, lin(431.4, 0.0, 299.2, 0.16)),
    "stiffness_TSL": (NAVY, (585, 990, 289, 448), hw_t2, lin(431.3, 0.2, 297.5, 1.0)),
    "torque_TSL": (NAVY, (97, 991, 581, 755), hw_t3, lin(733.1, 80, 582.6, 400)),
    "torque_PPO": (BLUE, (97, 991, 581, 755), hw_t3, lin(733.1, 80, 582.6, 400))})
hw["soft_patch_s"] = [round(float(hw_t3(310.6)), 3), round(float(hw_t3(778.7)), 3)]
json.dump({"sim": sim, "hardware": hw}, open(HERE + "/data/terrain_transition.json", "w"))
for src, dst in [("sim-002", "sim_layer_a"), ("sim-000", "sim_layer_b"), ("sim-004", "sim_layer_c"), ("hw-001", "hw_tsl"), ("hw-000", "hw_ppo")]:  # order as placed in the original figures
    shutil.copy(S + "/" + src + ".png", HERE + "/data/terrain_transition_" + dst + ".png")
print(sim["layer_boundaries_s"], hw["soft_patch_s"], {k: len(v["t"]) for k, v in list(sim.items())[:3]}, {k: (len(v["t"]), min(v["y"]), max(v["y"])) for k, v in hw.items() if isinstance(v, dict)})
