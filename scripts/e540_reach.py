"""E540: for each SITE-FREE open, is there a clear 2-segment path a->spot (layer L) + spot->b (other layer)?
Grid 0.1 mm, other-net copper inflated by clearance + track/2; connectivity via scipy label. Offline."""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent


def load(n, p):
    s = importlib.util.spec_from_file_location(n, ROOT / p)
    m = importlib.util.module_from_spec(s)
    sys.modules[n] = m
    s.loader.exec_module(m)
    return m


E = load("e539", "scripts/e539_diag.py")
A = E.A
OUT = ROOT / "runs/builder/e540"
OUT.mkdir(parents=True, exist_ok=True)
R = 0.1


def raster(b, net, layer, x0, y0, W, H, infl):
    g = np.zeros((H, W), bool)

    def disk(x, y, r):
        i0, i1 = int((x - r - x0) / R), int((x + r - x0) / R) + 1
        j0, j1 = int((y - r - y0) / R), int((y + r - y0) / R) + 1
        i0, j0 = max(i0, 0), max(j0, 0)
        if i1 <= 0 or j1 <= 0 or i0 >= W or j0 >= H:
            return
        xs = x0 + (np.arange(i0, min(i1, W)) + .5) * R
        ys = y0 + (np.arange(j0, min(j1, H)) + .5) * R
        g[j0:min(j1, H), i0:min(i1, W)] |= (xs[None] - x) ** 2 + (ys[:, None] - y) ** 2 <= r * r

    for t in b["tracks"]:
        if t[5] != layer or b["nets"][t[6]] == net:
            continue
        if max(t[0], t[2]) < x0 - 2 or min(t[0], t[2]) > x0 + W * R + 2 or max(t[1], t[3]) < y0 - 2 or min(t[1], t[3]) > y0 + H * R + 2:
            continue
        n = max(int(math.hypot(t[2] - t[0], t[3] - t[1]) / (R / 2)), 1)
        for k in range(n + 1):
            disk(t[0] + (t[2] - t[0]) * k / n, t[1] + (t[3] - t[1]) * k / n, t[4] / 2 + infl)
    for v in b["vias"]:
        if b["nets"][v[4]] != net:
            disk(v[0], v[1], v[2] / 2 + infl)
    for p in b["pads"]:
        if not (p[6] >> layer) & 1 or (p[7] and b["nets"][p[7]] == net):
            continue
        i0, i1 = int((p[0] - p[2] / 2 - infl - x0) / R), int((p[0] + p[2] / 2 + infl - x0) / R) + 1
        j0, j1 = int((p[1] - p[3] / 2 - infl - y0) / R), int((p[1] + p[3] / 2 + infl - y0) / R) + 1
        if i1 <= 0 or j1 <= 0 or i0 >= W or j0 >= H:
            continue
        g[max(j0, 0):min(j1, H), max(i0, 0):min(i1, W)] = True
    return g


def main():
    tab = json.load(open(ROOT / "runs/builder/e539/table.json"))["rows"]
    d = A.parse_board(E.DES)
    dv = {}
    for v in d["vias"]:
        dv.setdefault(d["nets"][v[4]], []).append(v)
    rows = []
    for k in (1, 2, 3):
        base = ROOT / f"runs/builder/e538/Aleste-520EX-t{k}"
        b = A.parse_board(base / "final.kicad_pcb")
        res = A.autopsy(base / "final.kicad_pcb", base / "input.kicad_pcb", E.DES, kicad=True)
        clr, vs = res["rules"]["clearance"], res["rules"]["via"]
        for r in [r for r in tab if r["run"] == k and r["class"] == "SITE-FREE"]:
            net, a, c = r["net"], r["a"], r["b"]
            xa, xb = sorted((a[0], c[0]))
            ya, yb = sorted((a[1], c[1]))
            x0, y0 = xa - 15, ya - 15
            W, H = int((xb - x0 + 15) / R), int((yb - y0 + 15) / R)
            sp = [v for v in dv[net] if x0 <= v[0] <= xb + 15 and y0 <= v[1] <= yb + 15 and E.room(b, v[0], v[1], net, vs, clr)[0]]
            trk = [t[4] for t in b["tracks"] if b["nets"][t[6]] == net]
            wid = max(trk) if trk else 0.2
            lab = []
            for L in (0, 1):
                g = raster(b, net, L, x0, y0, W, H, clr + wid / 2)
                for pt in (a, c):
                    i, j = int((pt[0] - x0) / R), int((pt[1] - y0) / R)
                    g[max(j - 2, 0):j + 3, max(i - 2, 0):i + 3] = False
                l, _ = ndi.label(~g)
                lab.append(l)

            def at(l, pt):
                return l[int((pt[1] - y0) / R), int((pt[0] - x0) / R)]

            best = []
            for s in sp:
                for L in (0, 1):
                    O = 1 - L
                    ok1 = bool(at(lab[L], a)) and at(lab[L], a) == at(lab[L], s)
                    ok2 = bool(at(lab[O], c)) and at(lab[O], c) == at(lab[O], s)
                    ok1r = bool(at(lab[L], c)) and at(lab[L], c) == at(lab[L], s)
                    ok2r = bool(at(lab[O], a)) and at(lab[O], a) == at(lab[O], s)
                    best.append(((s[0], s[1]), L, bool(ok1), bool(ok2), bool(ok1r), bool(ok2r)))
            clear = any((x[2] and x[3]) or (x[4] and x[5]) for x in best)
            half = any(x[2] or x[3] or x[4] or x[5] for x in best)
            rows.append({"run": k, "net": net, "spots": len(sp), "clear": bool(clear), "one_leg": bool(half), "detail": best})
    json.dump(rows, open(OUT / "table.json", "w"), indent=1)
    L = ["# E540 report (builder, informational)", "",
         "Grid 0.1 mm; other-net copper inflated by clearance + track/2; own-net copper ignored; spot = free designer via (E539).", "",
         "| run | net | free spots | clear 2-segment path | any single leg reachable |", "|--|--|--|--|--|"]
    for r in rows:
        L.append(f"| t{r['run']} | {r['net']} | {r['spots']} | {'YES' if r['clear'] else 'no'} | {'yes' if r['one_leg'] else 'no'} |")
    per = {k: sum(r["clear"] for r in rows if r["run"] == k) for k in (1, 2, 3)}
    call = "REACHABLE" if all(v >= 3 for v in per.values()) else "UNREACHABLE"
    L += ["", f"clear per run: {per}", f"CALL: {call}"]
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    print(per, call)


main()
