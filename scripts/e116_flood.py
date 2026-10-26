"""E116: flood the stub-search lattice from each pad of a lone net; name what closes it.
usage: python3 scripts/e116_flood.py -> runs/builder/e116/flood.json"""
import collections, json, math, os, sys
from pathlib import Path
os.environ.update(PCB_E091="1", PCB_E096="1", PCB_CORE_EXP_MULT="16", PCB_E114_ALLDIRECT="1")
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
O = ROOT / "runs/builder/e116"; O.mkdir(parents=True, exist_ok=True)
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/input.kicad_pcb"
cap = json.load(open(ROOT / "runs/builder/e113/cap.json"))["rows"]
S59 = sorted(n for n, v in cap.items() if v["in59"])
S41 = [n for n in S59 if "no_path_room" in cap[n].get("reason_x16", [])]
from router.bundle_core import core, stubs
from router.bundle_core.__main__ import find_required
from router.bundle_core.model import exempt_hit
CAPN = 250000
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def why(ck, ix, p, layer, net, exempt):
    """first reason the cell p is blocked (mirrors stubs._pt_ok), or None"""
    x0, y0, x1, y1 = ck.bbox
    if not (x0 + ck.gap <= p[0] <= x1 - ck.gap and y0 + ck.gap <= p[1] <= y1 - ck.gap):
        return "edge"
    r = ck.w / 2 + ck.cp
    for i in ix.near(p):
        rect, ly = ck.pads[i]
        if ly and layer not in ly: continue
        if exempt_hit(rect, exempt): continue
        if getattr(ck, "padnet", None) and ck.padnet[i] == net: continue
        if stubs.pt_rect(p, rect) < (ck.w / 2 + ck.padc[i] if i in getattr(ck, "padc", ()) else r):
            return "other_pad_clearance"
    for rect, ly in ck.keep:
        if layer in ly and stubs.pt_rect(p, rect) < ck.w / 2:
            return "keepout"
    for e in ck.edges:
        if stubs.pt_seg_lt(p[0], p[1], e[0], e[1], e[2], e[3], ck.gap):
            return "edge"
    for c, e, onet in ck.kept.near(layer, p[0], p[1], p[0], p[1], ck.w + ck.c):
        need = ck.w + ck.c if onet != net else ck.w
        if stubs.pt_seg_lt(p[0], p[1], c[0], c[1], e[0], e[1], need - 1e-6):
            return "kept_lane"
    return None


def flood(ck, ix, layer, net, P, Q, exempt, step):
    okc = {}
    pos = lambda k: (P[0] + k[0] * step, P[1] + k[1] * step)
    def ok(k):
        if k not in okc: okc[k] = stubs._pt_ok(ck, ix, pos(k), layer, net, exempt)
        return okc[k]
    seen = {(0, 0)}; fr = [(0, 0)]; meets = False; capped = False
    reach = 1.6 * step; closest = 1e9
    while fr:
        nf = []
        for k in fr:
            d = math.dist(pos(k), Q); closest = min(closest, d)
            if d <= reach: meets = True
            for dx, dy in DIRS:
                nk = (k[0] + dx, k[1] + dy)
                if nk not in seen and ok(nk):
                    seen.add(nk); nf.append(nk)
        fr = nf
        if len(seen) > CAPN: capped = True; break
    bs = set()
    for k in seen:
        for dx, dy in DIRS:
            nk = (k[0] + dx, k[1] + dy)
            if nk not in seen and not ok(nk): bs.add(nk)
    bnd = collections.Counter(why(ck, ix, pos(nk), layer, net, exempt) or "other" for nk in bs)
    return {"cells": len(seen), "capped": capped, "meets_goal": meets, "closest_mm": round(closest, 3),
            "start_ok": ok((0, 0)), "boundary": dict(bnd)}


ROWS = {}; CUR = [None]
orig = stubs.stub


def hook(ck, ix, layer, net, P, Q, exempt, step=None, max_exp=6000, confine=None):
    if net == CUR[0] and layer not in ROWS[net]["layers"] and max_exp > 12000:
        st = step or (ck.w + ck.c) / 2
        ROWS[net]["layers"][layer] = {
            "a": flood(ck, ix, layer, net, P, Q, exempt, st), "b": flood(ck, ix, layer, net, Q, P, exempt, st),
            "step": round(st, 4), "w": ck.w, "c": ck.c, "cp": round(ck.cp, 3), "pad_dist_mm": round(math.dist(P, Q), 3)}
    return orig(ck, ix, layer, net, P, Q, exempt, step, max_exp, confine)


stubs.stub = hook
req = find_required(src)
ctl = [x[0] for x in json.load(open(O / "laid.json")) if x[1] == "direct"][:5]
if len(sys.argv) > 1: S41 = []; ROWS.update({k: v for k, v in json.load(open(O / "flood.json")).items() if v["group"] == "fail"})
nl = 0
for grp, nets in (("fail", S41), ("control", ctl)):
    for n in nets:
        if grp == "control" and nl >= 5: break
        if grp == "control" and ROWS.get(n, {}).get("group") == "control": continue
        ROWS[n] = {"group": grp, "layers": {}}; CUR[0] = n
        core.ONLY_NETS = {n}
        lanes, st = core.plan(src, req, 60)
        ROWS[n]["laid"] = bool(lanes)
        if grp == "control" and not lanes: del ROWS[n]; continue
        nl += grp == "control"
        print(grp, n, ROWS[n]["laid"], {l: (v["a"]["cells"], v["b"]["cells"], v["a"]["meets_goal"]) for l, v in ROWS[n]["layers"].items()}, flush=True)
        json.dump(ROWS, open(O / "flood.json", "w"), indent=1)
