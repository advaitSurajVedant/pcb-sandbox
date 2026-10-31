"""E284 gate: per bundle, a3 weave mm (wires of other bundles between its wires) inside the bundle's lane span, from a
lanes-off bundle-only routed board. Marked if >= THR mm.
usage: python3 scripts/e284_gate.py <srambo|karabas> [alone_in] [off_routed] [lanes.json] [out.json]
Defaults: runs/builder/e279/d/<b>/{on/alone_in.kicad_pcb, off/routed.kicad_pcb, on/fr-work/lanes.json}.
Output: {bundle label: {"weave_mm", "marked", "nets"}}; nets = the marked nets lane_ribbon --lane-gate reads."""
import sys, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
THR = 5.0
NEAR = 1.5
src = (HERE / "e273_d2.py").read_text()
head = src.split("res = {}")[0]
head = head.replace("out.append((cls, w))", "out.append((cls, w, px, py, i))")
head = head.replace("Path(__file__)", "Path(HERE_FILE)")
g = {"__name__": "e284g", "HERE_FILE": str(HERE / "e273_d2.py")}
sys.path.insert(0, str(HERE))
exec(compile(head, "e273_head", "exec"), g)
S, ap, NM, ROOT = g["S"], g["ap"], g["NM"], g["ROOT"]
NAMES = {"srambo": "pcbench__srambo_1_srambo_1", "karabas": "pcbench__karabas-nano_karabas-nano-revB"}


def dseg(x, y, p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - p[0] - t * dx, y - p[1] - t * dy)


def gate(pre, alone, off, lanesf):
    only, _ = g["same_side"](NAMES[pre])
    bi = ap.parse_board(alone)
    bundles = ap.find_bundles(bi, str(alone), ap.ratsnest(bi, max_pads=5000))
    lanes = json.load(open(lanesf))
    b = ap.parse_board(off)
    NM.clear(); NM.update(dict(enumerate(b["nets"])))
    opn = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    nid = {x: i for i, x in enumerate(b["nets"])}
    sm = g["samples"](bundles, S.build_grid(b), ap._segs_by_net(b), opn, nid, only, len(b["layers"]))
    res = {}
    ALLSEGS = [(l["pts"][k], l["pts"][k + 1]) for l in lanes for k in range(len(l["pts"]) - 1)]
    for i, bd in enumerate(bundles):
        mine = [l for l in lanes if l["net"] in bd["nets"]]
        segs = ALLSEGS  # span = within 1.2 mm of any planned lane path (the E279 definition)
        w = sum(w for cls, w, px, py, j in sm if j == i and cls == "a3" and any(dseg(px, py, p, q) < 1.2 for p, q in segs))
        res["%s->%s#%d" % (bd.get("part_a", "?"), bd.get("part_b", "?"), i)] = {
            "weave_mm": round(w, 1), "marked": bool(mine) and w >= THR, "lanes": len(mine),
            "nets": sorted(l["net"] for l in mine)}
    # intruders: wires that weave through a victim run in other bundles' lanes; lay those too (E284 s1: victim-only gate
    # left karabas span weave at 106 mm). A bundle is marked if a lane of it runs within NEAR mm of a victim's lane.
    vict = [l for v in res.values() if v["marked"] for l in lanes if l["net"] in v["nets"]]
    vs = [(l["pts"][k], l["pts"][k + 1]) for l in vict for k in range(len(l["pts"]) - 1)]
    for v in res.values():
        if v["marked"] or not v["lanes"]:
            continue
        mine = [l for l in lanes if l["net"] in v["nets"]]
        if any(dseg(pt[0], pt[1], p, q) < NEAR for l in mine for pt in l["pts"] for p, q in vs):
            v["marked"] = True
            v["why"] = "intruder"
    return res


if __name__ == "__main__":
    pre = sys.argv[1]
    D = ROOT / "runs/builder/e279/d" / pre
    a = sys.argv[2:]
    alone = a[0] if len(a) > 0 else D / "on/alone_in.kicad_pcb"
    off = a[1] if len(a) > 1 else D / "off/routed.kicad_pcb"
    lanesf = a[2] if len(a) > 2 else D / "on/fr-work/lanes.json"
    outf = Path(a[3]) if len(a) > 3 else ROOT / "runs/builder/e284" / (pre + "_gate.json")
    r = gate(pre, alone, off, lanesf)
    outf.parent.mkdir(parents=True, exist_ok=True)
    outf.write_text(json.dumps(r, indent=1))
    mk = [k for k, v in r.items() if v["marked"]]
    print(pre, "bundles", len(r), "with lanes", sum(1 for v in r.values() if v["lanes"]), "marked", len(mk),
          "weave_total", round(sum(v["weave_mm"] for v in r.values()), 1))
