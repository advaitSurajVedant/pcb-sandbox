"""E609 step 2: control crossed rate, designer same-net, crosser class, pad layers. Offline."""
import json, math, re
from pathlib import Path
src = open("scripts/e609_needless.py").read()
exec(src[:src.index("E = R /")])
POW = re.compile(r"^(GND\w*|VCC\w*|VDD\w*|VSS\w*|\+?\d+(\.\d+)?V\d*|Net-\(1C1-Pad1\))$", re.I)
S1 = json.load(open(R/"runs/e609/needless.json"))
E = R / "runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2/pcbench__srambo_1_srambo_1/s0"
P = R / "runs/suites/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb"
job = {"srambo": (E/"routed.kicad_pcb", E/"input.kicad_pcb", R/"runs/fixtures/srambo_1_srambo_1/raw.kicad_pcb"),
       "P8000": (R/"runs/e579/dev/P8000_WDC_Emulator_P8000_WDC_Emulator_r1_v74/routed.kicad_pcb", P, R/"runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb")}


def netstats(b, name):
    nm = b["nets"]; idx = [i for i, n in enumerate(nm) if n == name]
    if not idx:
        return None
    i = idx[0]; L = b["layers"]
    tr = [t for t in b["tracks"] if t[6] == i]
    vi = [v for v in b["vias"] if v[4] == i]
    lay = sorted({L[t[5]] for t in tr}); ln = sum(math.hypot(t[2]-t[0], t[3]-t[1]) for t in tr)
    pads = [p for p in b["pads"] if p[7] == i]
    st = max((math.hypot(p[0]-q[0], p[1]-q[1]) for p in pads for q in pads), default=0)
    return {"layers": lay, "vias": len(vi), "len": round(ln, 1), "straight": round(st, 1), "wires": len(tr)}


def crossers(b, a, c, lays, skipnet):
    nm = b["nets"]; res = set()
    for t in b["tracks"]:
        if t[5] in lays and t[6] and nm[t[6]] != skipnet and inter(a, c, (t[0], t[1]), (t[2], t[3])):
            res.add(nm[t[6]])
    return res


def bucket(x):
    return "<15" if x < 15 else "15-30" if x <= 30 else ">30"


out = {}
md = ["# E609 step 2 (v74, informational)",
      "Control = planar-set nets, not power, 0 vias in our route; step 1 crossing test over each MST edge of their pads."]
for k, (r, i, d) in job.items():
    b = au.parse_board(Path(r)); bi = au.parse_board(Path(i)); bd = au.parse_board(Path(d))
    seg_in = au.ratsnest(bi, max_pads=5000)
    planar, _ = ns["via_plan_planar"](b, bi, None, str(i), seg_in, au._cross_adj(seg_in, 20.0))
    nm = b["nets"]; Ln = b["layers"]; rows = S1[k]["ours"]
    needn = {x["net"] for x in rows}
    npads = {}
    for p in b["pads"]:
        npads[nm[p[7]]] = npads.get(nm[p[7]], 0) + 1
    isp = lambda n: bool(POW.match(n)) or npads.get(n, 0) >= 10
    vnets = {v[4] for v in b["vias"]}
    pl = lambda p: [q for q in range(len(Ln)) if p[6] & (1 << q)]
    ctl = {"<15": [0, 0], "15-30": [0, 0], ">30": [0, 0]}; nctl = 0
    for ni, n in enumerate(nm):
        if not n or n not in planar or ni in vnets or isp(n):
            continue
        pads = [p for p in b["pads"] if p[7] == ni]
        if len(pads) < 2:
            continue
        nctl += 1; seen = {0}
        while len(seen) < len(pads):
            e = min(((x, y) for x in seen for y in range(len(pads)) if y not in seen),
                    key=lambda xy: math.hypot(pads[xy[0]][0]-pads[xy[1]][0], pads[xy[0]][1]-pads[xy[1]][1]))
            seen.add(e[1]); pa, pc = pads[e[0]], pads[e[1]]
            lays = sorted(set(pl(pa)) & set(pl(pc))) or pl(pa)
            a, c = (pa[0], pa[1]), (pc[0], pc[1]); ln = math.hypot(c[0]-a[0], c[1]-a[1])
            bk = bucket(ln); ctl[bk][0] += 1 if crossers(b, a, c, lays, n) else 0; ctl[bk][1] += 1
    ct = sum(v[0] for v in ctl.values()); cn = sum(v[1] for v in ctl.values())
    nd = {"<15": [0, 0], "15-30": [0, 0], ">30": [0, 0]}
    for x in rows:
        bk = bucket(x["line_mm"]); nd[bk][1] += 1; nd[bk][0] += 1 if x.get("cross_net") else 0
    ndx = sum(1 for x in rows if x.get("cross_net"))
    cls = {"power": 0, "bus": 0, "other": 0, "none": 0}; th = 0; pw_des0 = 0; B = {}; thnets = set()
    for x in rows:
        cn_ = x.get("cross_net")
        c_ = "none" if not cn_ else "power" if isp(cn_) else "bus" if cn_ in needn else "other"
        cls[c_] += 1
        if all(len(q) >= 2 for q in x["pad_layers"]):
            th += 1; thnets.add(x["net"])
        if c_ == "power" and x["cross_layer"] in bd["layers"]:
            dl = [bd["layers"].index(x["cross_layer"])]
            dc = crossers(bd, tuple(x["pads"][0]), tuple(x["pads"][1]), dl, x["net"])
            if not any(isp(z) for z in dc):
                pw_des0 += 1
        if x["net"] not in B:
            B[x["net"]] = {"ours": netstats(b, x["net"]), "des": netstats(bd, x["net"])}
    one = lambda n: B[n]["des"] and B[n]["des"]["vias"] == 0 and len(B[n]["des"]["layers"]) == 1
    dthn = [n for n in thnets if one(n)]; dall = [n for n in B if one(n)]
    n = len(rows); w = []
    if cn and 100*ct/cn >= 100*ndx/n - 15:
        w.append("NO-SIGNAL")
    if th/n >= .6 and thnets and len(dthn)/len(thnets) >= .6:
        w.append("WHOLE-LAYER")
    if cls["power"]/n >= .4 and pw_des0 >= .5*cls["power"]:
        w.append("POWER")
    if cls["bus"]/n >= .4:
        w.append("BUS")
    if n not in (40, 26):
        w = ["VOID"]
    w = w or ["MIXED"]
    out[k] = {"rows": n, "control_nets": nctl, "control": ctl, "needless_cross": nd, "class": cls, "through_hole_rows": th,
              "through_hole_nets": len(thnets), "designer_1layer_0via_of_th": len(dthn),
              "designer_1layer_0via_all": [len(dall), len(B)], "power_designer_none": pw_des0, "words": w, "B": B}
    md += [f"## {k}: rows {n}, words {w}",
           f"- A control: {nctl} nets, {ct}/{cn} lines crossed ({100*ct/max(cn,1):.0f}%); needless {ndx}/{n} ({100*ndx/n:.0f}%)",
           "  by length <15/15-30/>30: control " + " ".join(f"{v[0]}/{v[1]}" for v in ctl.values()) + " | needless " + " ".join(f"{v[0]}/{v[1]}" for v in nd.values()),
           f"- B designer same net, one layer 0 vias: all {len(dall)}/{len(B)} nets; through-hole nets {len(dthn)}/{len(thnets)}",
           f"- C crosser: {cls}; power crosser with no designer power wire there: {pw_des0}/{cls['power']}",
           f"- D through-hole rows {th}/{n}; other {n-th}"]
(R/"runs/e609/step2.json").write_text(json.dumps(out))
(R/"runs/e609/step2.md").write_text("\n".join(md)+"\n"); print("\n".join(md))
