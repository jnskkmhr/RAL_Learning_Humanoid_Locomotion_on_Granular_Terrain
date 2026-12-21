"""Minimal reader for pdftocairo SVG: yields drawn paths (outside <defs>) with style, absolute coordinates."""
import re, xml.etree.ElementTree as ET
import numpy as np
NS = "{http://www.w3.org/2000/svg}"
XL = "{http://www.w3.org/1999/xlink}href"
def mat(t):
    M = np.eye(3)
    if not t: return M
    for name, args in re.findall(r"(matrix|translate|scale)\(([^)]*)\)", t):
        a = [float(x) for x in re.split(r"[ ,]+", args.strip())]
        if name == "matrix": m = np.array([[a[0], a[2], a[4]], [a[1], a[3], a[5]], [0, 0, 1]])
        elif name == "translate": m = np.array([[1, 0, a[0]], [0, 1, a[1] if len(a) > 1 else 0], [0, 0, 1]])
        else: m = np.diag([a[0], a[1] if len(a) > 1 else a[0], 1])
        M = M @ m
    return M
def pts(d):
    tok = re.findall(r"[MLCZHVmlczhv]|-?\d*\.?\d+(?:[eE][-+]?\d+)?", d)
    out = []; subs = []; i = 0; cmd = None; cur = (0, 0)
    while i < len(tok):
        if tok[i].isalpha():
            cmd = tok[i]; i += 1
            if cmd in "Zz":
                if out: subs.append(out + [out[0]]); out = []
            continue
        if cmd == "M":
            if out: subs.append(out); out = []
            cur = (float(tok[i]), float(tok[i+1])); out.append(cur); i += 2; cmd = "L"
        elif cmd == "L":
            cur = (float(tok[i]), float(tok[i+1])); out.append(cur); i += 2
        elif cmd == "H":
            cur = (float(tok[i]), cur[1]); out.append(cur); i += 1
        elif cmd == "V":
            cur = (cur[0], float(tok[i])); out.append(cur); i += 1
        elif cmd == "C":
            cur = (float(tok[i+4]), float(tok[i+5])); out.append(cur); i += 6
        else:
            raise ValueError(cmd)
    if out: subs.append(out)
    return subs
def style(el):
    s = dict(el.attrib)
    for kv in s.get("style", "").split(";"):
        if ":" in kv:
            k, v = kv.split(":", 1); s[k.strip()] = v.strip()
    return s
def read(path):
    root = ET.parse(path).getroot()
    defs = {}
    for e in root.iter():
        if "id" in e.attrib: defs[e.attrib["id"]] = e
    out = []
    def walk(e, M, indefs):
        tag = e.tag.replace(NS, "")
        if tag in ("defs", "clipPath", "mask", "symbol", "pattern"): return
        M2 = M @ mat(e.attrib.get("transform"))
        if tag == "path":
            st = style(e)
            for sub in pts(e.attrib["d"]):
                a = np.array(sub); a = (M2 @ np.c_[a, np.ones(len(a))].T).T[:, :2]
                out.append(dict(kind="path", xy=a, stroke=st.get("stroke", "none"), fill=st.get("fill", "black"),
                                lw=float(st.get("stroke-width", 1)), dash=st.get("stroke-dasharray", ""), op=st.get("fill-opacity", "1")))
        elif tag == "use":
            ref = e.attrib.get(XL, "")[1:]
            x = float(e.attrib.get("x", 0)); y = float(e.attrib.get("y", 0))
            p = (M2 @ np.array([x, y, 1]))[:2]
            out.append(dict(kind="use", ref=ref, xy=np.array([p]), stroke="", fill=style(e).get("fill", "")))
        elif tag == "image":
            out.append(dict(kind="image", M=M2, w=float(e.attrib.get("width", 0)), h=float(e.attrib.get("height", 0)), href=e.attrib.get(XL, "")[:40], xy=np.zeros((1, 2)), stroke="", fill=""))
        for c in e: walk(c, M2, indefs)
    walk(root, np.eye(3), False)
    return out
if __name__ == "__main__":
    import sys
    for i, o in enumerate(read(sys.argv[1])):
        if o["kind"] == "use" and o["ref"].startswith("glyph"): continue
        a = o["xy"]
        print(i, o["kind"], o.get("ref", ""), "n=%d" % len(a), "st=%s" % o["stroke"], "fill=%s" % o["fill"], "lw=%s" % o.get("lw", ""), "dash=%s" % o.get("dash", ""),
              "bbox=(%.1f,%.1f)-(%.1f,%.1f)" % (a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()))
