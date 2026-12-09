"""E609: per needless via, what crossed the pad-to-pad line on the pad layer. Offline, no routing."""
import importlib.util, sys, inspect, json, math
from pathlib import Path
R = Path("/home/advait/pcb-sandbox")
sp = importlib.util.spec_from_file_location("au", R / "tools/autopsy.py"); au = importlib.util.module_from_spec(sp)
sys.modules["au"] = au; sp.loader.exec_module(au)
src = inspect.getsource(au.via_plan)
src = src[:src.index("    ours = [v for v in b")] + "    return planar, by_net\n"
ns = dict(vars(au)); exec(src.replace("def via_plan", "def via_plan_planar"), ns)


def seg_pt(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; L = dx*dx + dy*dy
    t = 0 if L == 0 else max(0, min(1, ((px-ax)*dx + (py-ay)*dy) / L))
    return math.hypot(px - ax - t*dx, py - ay - t*dy)


def inter(a, b, c, d):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
    return o(a, b, c)*o(a, b, d) < 0 and o(c, d, a)*o(c, d, b) < 0


def rows_for(routed, inp):
    b = au.parse_board(Path(routed)); bi = au.parse_board(Path(inp))
    seg_in = au.ratsnest(bi, max_pads=5000)
    planar, _ = ns["via_plan_planar"](b, bi, None, str(inp), seg_in, au._cross_adj(seg_in, 20.0))
    nm = b["nets"]; L = b["layers"]
    out = []
    for v in b["vias"]:
        if not v[4] or nm[v[4]] not in planar:
            continue
        net = nm[v[4]]
        pads = sorted((p for p in b["pads"] if p[7] == v[4]), key=lambda p: math.hypot(p[0]-v[0], p[1]-v[1]))
        pa = pads[:2]
        if len(pa) < 2:
            out.append({"net": net, "via": [round(v[0], 2), round(v[1], 2)], "note": "<2 pads"}); continue
        pl = lambda p: [i for i in range(len(L)) if p[6] & (1 << i)]
        lays = sorted(set(pl(pa[0])) & set(pl(pa[1]))) or pl(pa[0])
        a, c = (pa[0][0], pa[0][1]), (pa[1][0], pa[1][1])
        best = None
        for t in b["tracks"]:
            if t[5] not in lays or t[6] == v[4] or not t[6]:
                continue
            if inter(a, c, (t[0], t[1]), (t[2], t[3])):
                d = seg_pt(v[0], v[1], t[0], t[1], t[2], t[3])
                if best is None or d < best[0]:
                    best = (d, nm[t[6]], L[t[5]])
        near = min((seg_pt(v[0], v[1], t[0], t[1], t[2], t[3]) for t in b["tracks"] if t[5] in lays and t[6] != v[4]), default=None)
        own = min(math.hypot(p[0]-v[0], p[1]-v[1]) for p in pa)
        out.append({"net": net, "via": [round(v[0], 2), round(v[1], 2)], "pads": [[round(p[0], 2), round(p[1], 2)] for p in pa],
                    "pad_layers": [[L[i] for i in pl(p)] for p in pa], "line_mm": round(math.hypot(c[0]-a[0], c[1]-a[1]), 2),
                    "cross_net": best[1] if best else None, "cross_dist_mm": round(best[0], 2) if best else None,
                    "cross_layer": best[2] if best else None, "cross_one_layer": (best[1] in planar) if best else None,
                    "nearest_other_wire_mm": round(near, 2) if near is not None else None, "own_pad_mm": round(own, 2),
                    "laid_earlier": "order unknown"})
    return out


def word(rows):
    n = len(rows)
    c = sum(1 for r in rows if r.get("cross_one_layer"))
    room = sum(1 for r in rows if r.get("cross_net") is None and (r.get("nearest_other_wire_mm") is None or r["nearest_other_wire_mm"] > 1.0))
    return {"n": n, "crossed_by_one_layer_net": c, "no_wire_within_1mm": room,
            "CROSSED": bool(n and c/n >= .6), "ROOM": bool(n and room/n >= .6)}


E = R / "runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2/pcbench__srambo_1_srambo_1/s0"
P = R / "runs/suites/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb"
PD = R / "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"
job = {"srambo": (E/"routed.kicad_pcb", E/"input.kicad_pcb", R/"runs/fixtures/srambo_1_srambo_1/raw.kicad_pcb"),
       "P8000": (R/"runs/e579/dev/P8000_WDC_Emulator_P8000_WDC_Emulator_r1_v74/routed.kicad_pcb", P, PD)}
res = {}
for k, (r, i, d) in job.items():
    ours = rows_for(r, i); des = rows_for(d, i)
    res[k] = {"ours": ours, "designer": des, "ours_word": word(ours), "designer_word": word(des)}
    print(k, "ours", len(ours), "designer", len(des), word(ours))
(R/"runs/e609").mkdir(exist_ok=True)
json.dump(res, open(R/"runs/e609/needless.json", "w"))
