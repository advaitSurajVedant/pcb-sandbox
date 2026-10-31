"""E279 s5 part B: a3 weave mm in ribbon span vs legs, lanes off vs on. Informational."""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
src = (HERE / "e273_d2.py").read_text()
head = src.split("res = {}")[0]
head = head.replace("out.append((cls, w))", "out.append((cls, w, px, py))")
head = head.replace("Path(__file__)", "Path(HERE_FILE)")
g = {"__name__": "e279w", "HERE_FILE": str(HERE / "e273_d2.py")}
exec(compile(head, "e273_head", "exec"), g)
S, ap, E, NM = g["S"], g["ap"], g["E"], g["NM"]
ROOT = g["ROOT"]
D = ROOT / "runs/builder/e279/d"


def dseg(x, y, p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - p[0] - t * dx, y - p[1] - t * dy)


out = {}
for pre, name in (("srambo", "pcbench__srambo_1_srambo_1"), ("karabas", "pcbench__karabas-nano_karabas-nano-revB")):
    only, _ = g["same_side"](name)
    al = D / pre / "on/alone_in.kicad_pcb"
    bi = ap.parse_board(al)
    bundles = ap.find_bundles(bi, str(al), ap.ratsnest(bi, max_pads=5000))
    lanes = json.load(open(D / pre / "on/fr-work/lanes.json"))
    segs = [(l["pts"][i], l["pts"][i + 1]) for l in lanes for i in range(len(l["pts"]) - 1)]
    for tag in ("off", "on"):
        b = ap.parse_board(D / pre / tag / "routed.kicad_pcb")
        NM.clear()
        NM.update(dict(enumerate(b["nets"])))
        opn = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
        nid = {x: i for i, x in enumerate(b["nets"])}
        sm = g["samples"](bundles, S.build_grid(b), ap._segs_by_net(b), opn, nid, only, len(b["layers"]))
        r = {"span": 0.0, "legs": 0.0}
        for cls, w, px, py in sm:
            if cls == "a3":
                r["span" if any(dseg(px, py, p, q) < 1.2 for p, q in segs) else "legs"] += w
        r = {k: round(v) for k, v in r.items()}
        r["open_nets"] = len(opn)
        out[pre + "/" + tag] = r
        print(pre, tag, r, flush=True)
(D / "weave.json").write_text(json.dumps(out))
