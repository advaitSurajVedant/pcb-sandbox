"""E539: per via-open on Aleste after the finisher: does the designer's via spot have room on our board?
usage: uv run python scripts/e539_diag.py   (offline; writes runs/builder/e539/report.md + table.json)"""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)

OUT = ROOT / "runs/builder/e539"
DES = ROOT / "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb"
MARGIN = 15.0


def seg_dist(px, py, t):
    x1, y1, x2, y2 = t[:, 0], t[:, 1], t[:, 2], t[:, 3]
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    u = np.where(L > 0, ((px - x1) * dx + (py - y1) * dy) / np.where(L > 0, L, 1), 0).clip(0, 1)
    return np.hypot(px - (x1 + u * dx), py - (y1 + u * dy))


def room(b, x, y, net_name, vsize, clr):
    """(free, blockers): via of vsize at x,y vs other-net copper on any layer of our board (pads as rects)."""
    r = vsize / 2
    nets = b["nets"]
    blk = set()
    T = np.array([t[:4] + [t[4], t[6]] for t in b["tracks"]], float) if b["tracks"] else np.zeros((0, 6))
    if len(T):
        d = seg_dist(x, y, T) - T[:, 4] / 2 - r
        for i in np.nonzero(d < clr)[0]:
            if nets[int(T[i, 5])] != net_name: blk.add(nets[int(T[i, 5])])
    for v in b["vias"]:
        if nets[v[4]] != net_name and math.hypot(v[0] - x, v[1] - y) - v[2] / 2 - r < clr:
            blk.add(nets[v[4]] or "(no net)")
    for p in b["pads"]:
        if nets[p[7]] == net_name and p[7]: continue
        dx = max(abs(x - p[0]) - p[2] / 2, 0); dy = max(abs(y - p[1]) - p[3] / 2, 0)
        if math.hypot(dx, dy) - r < clr:
            blk.add(nets[p[7]] if p[7] else "(pad no net)")
    return (not blk), sorted(blk)


def main():
    d = A.parse_board(DES)
    dvias = {}
    for v in d["vias"]:
        dvias.setdefault(d["nets"][v[4]], []).append(v)
    rows, summ = [], {}
    for k in (1, 2, 3):
        base = ROOT / f"runs/builder/e538/Aleste-520EX-t{k}"
        res = A.autopsy(base / "final.kicad_pcb", base / "input.kicad_pcb", DES, kicad=True)
        b = A.parse_board(base / "final.kicad_pcb")
        clr, vs = res["rules"]["clearance"], res["rules"]["via"]
        cnt = {"SITE-FREE": 0, "NO-ROOM": 0, "NO-DESIGNER-VIA": 0, "LAYER-OUT-OF-REACH": 0}
        for o in res["list"]:
            if o["class"] != "via": continue
            x0, x1 = sorted((o["a"][0], o["b"][0])); y0, y1 = sorted((o["a"][1], o["b"][1]))
            vv = [v for v in dvias.get(o["net"], []) if x0 - MARGIN <= v[0] <= x1 + MARGIN and y0 - MARGIN <= v[1] <= y1 + MARGIN]
            if not vv:
                cls, free, blk = "NO-DESIGNER-VIA", 0, []
            else:
                chk = [room(b, v[0], v[1], o["net"], vs, clr) for v in vv]
                free = sum(1 for c in chk if c[0])
                blk = sorted({n for c in chk for n in c[1]})[:5]
                cls = "SITE-FREE" if free else "NO-ROOM"
            cnt[cls] += 1
            rows.append({"run": k, "net": o["net"], "a": o["a"], "b": o["b"], "len": o["length"], "dvias": len(vv), "free": free, "class": cls, "blockers": blk})
        summ[f"t{k}"] = {"layers": b["layers"], "via_opens": sum(cnt.values()), **cnt}
    json.dump({"summary": summ, "rows": rows}, open(OUT / "table.json", "w"), indent=1)
    L = ["# E539 report (builder, informational)", "", "Board: 2 copper layers (F.Cu, B.Cu) -> LAYER-OUT-OF-REACH is impossible by construction.",
         "Designer via spots = designer vias of the same net within the open's pad bbox +15 mm; room = via 1.0 mm, clearance 0.15 vs other-net tracks/vias/pads (pads as rects) on our final board.", "",
         "| run | via opens | SITE-FREE | NO-ROOM | NO-DESIGNER-VIA | LAYER-OUT |", "|--|--|--|--|--|--|"]
    for t, s in summ.items():
        L.append(f"| {t} | {s['via_opens']} | {s['SITE-FREE']} | {s['NO-ROOM']} | {s['NO-DESIGNER-VIA']} | {s['LAYER-OUT-OF-REACH']} |")
    L += ["", "## Per open", "| run | net | len mm | designer vias near | free | class | blockers |", "|--|--|--|--|--|--|--|"]
    for r in rows:
        L.append(f"| t{r['run']} | {r['net']} | {r['len']} | {r['dvias']} | {r['free']} | {r['class']} | {', '.join(r['blockers'])} |")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    for t, s in summ.items(): print(t, json.dumps(s))


main()
