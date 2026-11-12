import sys, math, json
from pathlib import Path
sys.path.insert(0, '.')
from router.fr_keepout import rules as R
from eval import sexpr, geom
E = Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
rows = {}
for d in sorted(E.glob("*")):
    s = d / "s0"
    if not (s / "fr-work" / "board.dsn").exists():
        continue
    text = (s / "fr-work" / "board.dsn").read_text(errors="replace")
    dflt = R.default_clearance_um(text) / 1000
    tree = sexpr.parse_file(s / "input.kicad_pcb")
    nm = geom.netmap(tree)
    pads = []
    for fp in sexpr.children(tree, "footprint"):
        at = sexpr.find(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0
        for p in sexpr.children(fp, "pad"):
            if p[2] == "np_thru_hole":
                continue
            net = geom.net_of(p, nm)
            if not net:
                continue
            pa = sexpr.find(p, "at")
            x, y = geom.transform(fx, fy, fa, float(pa[1]), float(pa[2]))
            ang = math.radians(fa + (float(pa[3]) if len(pa) > 3 and not isinstance(pa[3], list) else 0.0))
            sz = sexpr.find(p, "size")
            w, h = float(sz[1]), float(sz[2])
            hx = (abs(w * math.cos(ang)) + abs(h * math.sin(ang))) / 2
            hy = (abs(w * math.sin(ang)) + abs(h * math.cos(ang))) / 2
            lay = sexpr.find(p, "layers")
            top = any(str(l) in ("F.Cu", "*.Cu") for l in lay[1:]) if lay is not None else True
            bot = any(str(l) in ("B.Cu", "*.Cu") for l in lay[1:]) if lay is not None else False
            pads.append((x, y, hx, hy, net, top, bot))
    pads.sort()
    tight = near = pairs = 0
    for i, a in enumerate(pads):
        for b in pads[i + 1:]:
            if b[0] - b[2] > a[0] + a[2] + 0.5:
                if b[0] - a[0] > 4:
                    break
                continue
            if a[4] == b[4] or not ((a[5] and b[5]) or (a[6] and b[6])):
                continue
            gx = abs(a[0] - b[0]) - a[2] - b[2]
            gy = abs(a[1] - b[1]) - a[3] - b[3]
            g = max(gx, gy) if (gx > 0 and gy > 0) is False else math.hypot(gx, gy)
            if g < 0:
                continue
            pairs += 1
            if g < dflt + 0.05:
                near += 1
            if g < dflt * 1.0 + 0.0 + 0.2:
                tight += 1
    rows[d.name.split("__", 1)[1][:28]] = dict(dflt=dflt, pads=len(pads), gap_lt_clr_p0_05=near, gap_lt_clr_p0_2=tight)
json.dump(rows, open("runs/builder/e523/gaps.json", "w"))
for k, v in rows.items():
    if any(x in k for x in ("ExG", "74Logic", "mppt", "P8000", "Thinker", "AmpOne")):
        print(k, v)
print(len(rows), "boards")
