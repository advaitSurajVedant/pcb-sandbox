"""E265 step 1. Usage: e265_diag.py <board-substring> -> runs/builder/e265/<stem>.json
Part A: the no-path opens of E262 (alone False): search again with ONE setting changed (A..E), lay each found path ALONE, KiCad DRC.
Part B: the E262 batch rejects (alone True, kept False): lay alone at default, DRC, rules of the new errors."""
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import router.learn.viaspot.maze_finisher as MF  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402

AD = ROOT / "runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2"
f = [p for p in sorted(AD.glob("*.json")) if sys.argv[1] in p.name][0]
stem = f.stem
d = json.load(open(f))
e262 = json.load(open(ROOT / "runs/builder/e262" / (stem + ".json")))
EV = ROOT / "runs/eval/own-finisher@v1-e14-c1/dev-v2-rs2" / stem / "s0"
routed, inp = EV / "routed.kicad_pcb", EV / "input.kicad_pcb"
OUT = ROOT / "runs/builder/e265"
OUT.mkdir(parents=True, exist_ok=True)
ops = [o for o in d["list"] if o["class"] in ("free", "via")]
rows = e262["rows"]
assert len(ops) == len(rows)
noP = [o for o, r in zip(ops, rows) if not r["alone"]]
rej = [o for o, r in zip(ops, rows) if r["alone"] and r.get("kept") is False]
txt = routed.read_text()
ids = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
before0, _, bt0 = last_pass._score(routed, inp)
pro = json.loads(routed.with_suffix(".kicad_pro").read_text()).get("net_settings", {})
cls_cl = {c["name"]: float(c.get("clearance") or 0) for c in pro.get("classes", [])}
dflt = cls_cl.get("Default", 0.0)
pats = pro.get("netclass_patterns", [])


def net_class_clr(net):
    for p in pats:
        try:
            if re.fullmatch(p["pattern"].replace("*", ".*"), net) or p["pattern"] == net:
                return cls_cl.get(p["netclass"]) or dflt
        except re.error:
            pass
    return dflt


class F2(MF.Finisher):
    wide = False

    def _cells(self, gr, p, k):
        if not self.wide:
            return super()._cells(gr, p, k)
        out = set()
        gy, gx = gr.cell(p[0], p[1])
        for L in range(self.nl):
            if not p[6] & (1 << L):
                continue
            for r in range(0, 12):
                hit = None
                for dy in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        if max(abs(dy), abs(dx)) != r:
                            continue
                        y, x = gy + dy, gx + dx
                        if 0 <= y < gr.H and 0 <= x < gr.W and gr.full[L][y, x] in (0, k):
                            hit = (L, y, x)
                            break
                    if hit:
                        break
                if hit:
                    out.add(hit)
                    break
        return out


def make(setting, o=None):
    F = F2(routed, inp)
    base = float(F.A.board_rules(str(inp), None, routed=F.b)["clearance"])
    if setting == "A":
        F.rules["clearance"] = base
    elif setting == "B":
        F.rules["clearance"] = max(base, net_class_clr(o["net"]) if o else 0)
    elif setting == "C":
        F.vsize = F.rules["via"]
    elif setting == "D":
        F.wide = True
    elif setting == "E":
        og = F.grid

        def grid(w, F=F):
            if w not in F.grids:
                F.grids[w] = F.A.Grid(F.b, F.rules["clearance"], w, max(F.rules["via"], F.vsize), F.rules["edge_clearance"], pitch=None)
                g2 = F.grids[w].g / 2
                F.grids[w] = F.A.Grid(F.b, F.rules["clearance"], w, max(F.rules["via"], F.vsize), F.rules["edge_clearance"], pitch=g2)
            return F.grids[w]
        F.grid = grid
    return F


def alone_drc(F, o, res, tag):
    ls, uu = MF.lines_for(F, ids, o["net"], res)
    cand = OUT / ("w_%s_%s.kicad_pcb" % (stem[-12:], tag))
    MF.write(routed, cand, [ls])
    after, report, bt1 = last_pass._score(cand, inp)
    new = {t: n - bt0.get(t, 0) for t, n in bt1.items() if n > bt0.get(t, 0)}
    return {"new_shorts": max(0, after[0] - before0[0]), "new_drc": max(0, after[2] - before0[2]), "types": new}


def one(F, o, tag):
    t = time.time()
    try:
        res = F.lay(o, None)
    except Exception as e:  # noqa: BLE001
        return {"found": False, "err": str(e)[:60]}
    if not res:
        return {"found": False, "s": round(time.time() - t, 1)}
    r = {"found": True, "vias": len(res["vias"]), "s": round(time.time() - t, 1)}
    r.update(alone_drc(F, o, res, tag))
    r["legal"] = r["new_shorts"] == 0 and r["new_drc"] == 0 and not r["types"]
    return r


res = {"board": stem, "n_noP": len(noP), "n_rej": len(rej), "A": [], "B": [], "C": [], "D": [], "E": [], "rej": []}
for s in "ACDE":
    F = make(s)
    for i, o in enumerate(noP):
        r = one(F, o, s)
        r["net"], r["cls"] = o["net"], o["class"]
        res[s].append(r)
for i, o in enumerate(noP):
    F = make("B", o)
    r = one(F, o, "B")
    r["net"], r["cls"] = o["net"], o["class"]
    res["B"].append(r)
F = make("default")
for o in rej:
    r = one(F, o, "R")
    r["net"], r["cls"] = o["net"], o["class"]
    res["rej"].append(r)
(OUT / (stem + ".json")).write_text(json.dumps(res))
print(json.dumps({"board": stem[-25:], "noP": len(noP), "rej": len(rej),
                  **{s: [sum(x["found"] for x in res[s]), sum(bool(x.get("legal")) for x in res[s])] for s in "ABCDE"},
                  "rej_legal": sum(bool(x.get("legal")) for x in res["rej"])}))
