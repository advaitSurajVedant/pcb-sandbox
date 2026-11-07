"""E418 s2: lift only the named net near the stuck wire (r mm), lay stuck net, re-lay lifted net, DRC.
usage: /usr/bin/python3 scripts/e418_lift.py <wi> -> runs/builder/e418/lift_w<wi>.json  (scratch, informational)"""
import json, sys, re, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
wi = int(sys.argv[1])
src = (ROOT / "scripts/e414_pairs.py").read_text().split('out = {"sq"')[0]
g = {"__name__": "x", "__file__": str(ROOT / "scripts/e414_pairs.py")}
sys.argv = ["x", str(wi)]
exec(src, g)
E = g["g"]["g"] if "g" in g["g"] and isinstance(g["g"]["g"], dict) else g["g"]
MF, F, R3, lifted, bk = E["MF"], E["F"], E["R3"], E["lifted"], E["bk"]
BASE, inp, A, Fin, NETS = g["BASE"], g["inp"], g["A"], g["Fin"], g["NETS"]
D = ROOT / "runs/builder/e418"
D.mkdir(parents=True, exist_ok=True)
ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', Path(BASE).read_text(), re.M)}
r00 = A.autopsy(str(BASE), str(inp))
objs = {o["net"]: o for o in r00["list"] if o["net"] in NETS}
SCK = None
try:
    SCK = json.load(open(ROOT / ("runs/builder/e414/sck_w%d.json" % wi)))["minimal"]
except Exception:
    pass
plan = [("+BATT", {"GND"}), ("NRF_CSN", {"CHUK_P_GND"})]
import numpy as np
H2H, holes = E["H2H"], E["holes"]
class Fin2(Fin):
    """paint also blocks every net around a new via's hole (hole_to_hole), same net included"""
    def paint(self, net, w, segs, vias):
        super().paint(net, w, segs, vias)
        vd = (self.vdrill or 0.3) / 2
        R = 2 * vd + H2H + 0.02
        for gr in self.grids.values():
            ys = gr.y0 + np.arange(gr.H) * gr.g; xs = gr.x0 + np.arange(gr.W) * gr.g
            X, Y = np.meshgrid(xs, ys)
            for x, y in vias:
                gr.vfull[(X - x) ** 2 + (Y - y) ** 2 < R * R] = 10 ** 6
def lay2(Fn, o):
    res = Fn.lay(o)
    if not res:
        res = Fn.lay(o, via_cost=1)
    return res
out = []
for net, lift in plan:
    o0 = objs.get(net)
    if not o0:
        continue
    for r in (2, 5):
        tag = "e418s2_w%d_%s_r%d" % (wi, net, r)
        dst, n = g["make"](tag, lift, (o0["a"], o0["b"]), r)
        row = {"net": net, "lift": sorted(lift), "r": r, "lifted_items": n}
        t0 = time.time()
        try:
            r0 = A.autopsy(str(dst), str(inp))
            todo = [o for o in r0["list"] if o["net"] == net or o["net"] in lift]
            stuck = [o for o in todo if o["net"] == net]
            relay = sorted([o for o in todo if o["net"] != net], key=lambda o: -o["length"])
            Fn = Fin2(str(dst), str(inp))
            laid = []
            row["stuck_laid"] = False
            for o in stuck:
                res = lay2(Fn, o)
                if res:
                    ls, _ = MF.lines_for(Fn, ids, o["net"], res)
                    laid.append(ls)
                    Fn.paint(Fn.idx[o["net"]], res["w"], res["segs"], res["vias"])
                    row["stuck_laid"] = True
            row["relay_total"] = len(relay)
            row["relay_laid"] = 0
            for o in relay:
                res = lay2(Fn, o)
                if res:
                    ls, _ = MF.lines_for(Fn, ids, o["net"], res)
                    laid.append(ls)
                    Fn.paint(Fn.idx[o["net"]], res["w"], res["segs"], res["vias"])
                    row["relay_laid"] += 1
            cur = D / (tag + "_out.kicad_pcb")
            MF.write(dst, cur, laid)
            F._sidecars(lifted, cur)
            F.refill(cur)
            dd = F.drc(cur)
            nd = F.vdelta(F.vkeys(dd), bk)
            row["dangling"] = nd.pop("track_dangling|Track", 0)
            row["new_drc"] = nd
            row["kicad_missing"] = sum(R3.open_by_net(dd).values())
        except Exception as e:  # noqa: BLE001
            row["error"] = repr(e)[:200]
        row["s"] = round(time.time() - t0)
        out.append(row)
        print(json.dumps(row), flush=True)
        json.dump(out, open(D / ("lift2_w%d.json" % wi), "w"), indent=1, default=str)
