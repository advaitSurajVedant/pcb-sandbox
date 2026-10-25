"""E087 (measure only): replay the designer's bus wires through the bundle core's own rules.
Run with system python (pcbnew): /usr/bin/python3 scripts/e087_replay.py <board> [<board>...]
Writes runs/builder/e087/<board>.json and prints one line per board. Changes nothing in router/.

Setup = what prep3 of router/e077_ceiling.py does: the core plans the stripped board (arm0 input, no copper); we capture
its data (d, grid, ribbons, placed corridors) and then test each designer bus segment of the arm-1 bus nets."""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pcbnew  # noqa: E402

from router import e077_ceiling as E  # noqa: E402
from router.bundle_core import core, corridor, model  # noqa: E402
from router.fr_keepout import lanes as L, plan_input  # noqa: E402

NM = 1e6
DRY = ROOT / "runs/builder/e077/e086dry"
OUT = ROOT / "runs/builder/e088/replay"
TESTS = ["layer", "width", "pad", "keepout", "edge", "clear_other_net", "over_cap", "outside_corridor"]


def capture(a0):
    cap = {}
    ol, os_ = plan_input.load, corridor.search

    def load(*a, **k):
        d = ol(*a, **k)
        cap["d"] = d
        return d

    def search(rb, grid, conns, pitch, *a, **k):
        r = os_(rb, grid, conns, pitch, *a, **k)
        cap.update(rb=rb, grid=grid, r=r, conns=list(conns), pitch=pitch)
        return r

    plan_input.load, corridor.search = load, search
    core.plan_input.load = load
    try:
        lanes, st = core.plan(a0, None, 150.0)
    finally:
        plan_input.load, corridor.search = ol, os_
    cap["st"] = st
    cap["lanes"] = lanes
    return cap


def cells_along(grid, a, b):
    """Cells a segment passes through (sampled) as an ordered list."""
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (grid.cell / 8)) + 1)
    out = []
    for k in range(n + 1):
        t = k / n
        c = grid.cell_of(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if not out or out[-1] != c:
            out.append(c)
    return out


def run(board):
    wd = DRY / board
    a0 = wd / "arm0" / "input.kicad_pcb"
    designer = pcbnew.LoadBoard(str(E.FIX / board / "raw.kicad_pcb"))
    clr = designer.GetDesignSettings().m_MinClearance / NM or 0.2
    segs = E.segs_of(designer)
    bus, groups = E.bus_nets(segs, clr)
    cap = capture(a0)
    d, grid, rb, r, st = cap["d"], cap["grid"], cap["rb"], cap["r"], cap["st"]
    by_id = {c["id"]: c for c in cap["conns"]}
    ck = model.Checker(d)
    ck.kept = model.KeptDict()
    # designer bus copper on the Checker as "kept" (other nets), per layer name
    lname = {pcbnew.F_Cu: "F.Cu", pcbnew.B_Cu: "B.Cu"}
    m = core.canon_layers(d, a0)  # also maps user names; harmless on re-run
    bs = [s for s in segs if s[0] in bus]
    for s in bs:
        ly = lname.get(s[1], designer.GetLayerName(s[1]))
        ck.kept.setdefault(ly, None)
        ck.kept[ly].append(((s[2], s[3]), (s[4], s[5]), s[0]))
    # corridor cells per net
    net_cells, net_layer, net_state = defaultdict(set), {}, {}
    for gi, g in enumerate(rb):
        pl = next((p for p in r["placed"] if p["group"] == gi), None)
        cs = set()
        if pl:
            for kind, layer, sx, sy in pl["sides"]:
                cs.add((sx, sy))
                cs.add((sx + 1, sy) if kind == "h" else (sx, sy + 1))
            if not pl["sides"]:
                cs |= {grid.cell_of(*_ends[0]) for _ends in [(by_id[g["conns"][0]]["a"],)]}
        for cid in g["conns"]:
            n = by_id[cid]["net"]
            net_state[n] = "placed" if pl else "unplaced"
            if pl:
                net_cells[n] |= cs
                net_layer[n] = pl["layer"]
    # crossings per side/layer/net
    cross = defaultdict(set)
    seg_cross = {}
    for i, s in enumerate(bs):
        ly = lname.get(s[1], designer.GetLayerName(s[1]))
        cl = cells_along(grid, (s[2], s[3]), (s[4], s[5]))
        keys = []
        for c0, c1 in zip(cl, cl[1:]):
            if c0[1] == c1[1] and abs(c0[0] - c1[0]) == 1:
                keys.append(("h", ly, min(c0[0], c1[0]), c0[1]))
            elif c0[0] == c1[0] and abs(c0[1] - c1[1]) == 1:
                keys.append(("v", ly, c0[0], min(c0[1], c1[1])))
            else:  # diagonal step: count both sides it touches
                keys.append(("h", ly, min(c0[0], c1[0]), c0[1]))
                keys.append(("v", ly, c1[0], min(c0[1], c1[1])))
        seg_cross[i] = keys
        for k in keys:
            cross[k].add(s[0])
    over = {k for k, ns in cross.items() if len(ns) > grid.capacity(*k)}
    # per segment tests
    first, anyc = Counter(), Counter()
    net_first, net_any = defaultdict(set), defaultdict(set)
    segs_n = Counter()
    in_len = {"in": 0.0, "dil": 0.0, "tot": 0.0}
    for i, s in enumerate(bs):
        net = s[0]
        ly = lname.get(s[1], designer.GetLayerName(s[1]))
        a, b = (s[2], s[3]), (s[4], s[5])
        w = s[6]
        rej = []
        if ly not in grid.layers:
            rej.append("layer")
        if w > ck.w + 1e-6:
            rej.append("width")
        padv = keepv = edgev = clv = 0
        rr = ck.w / 2 + ck.c
        for pi, (rect, pl) in enumerate(ck.pads):
            if d["obst_net"][pi] == net:
                continue
            if pl and ly not in pl:
                continue
            if L.seg_rect(a, b, rect) < rr:
                padv += 1
        if padv:
            rej.append("pad")
        for rect, pl in ck.keep:
            if ly in pl and L.seg_rect(a, b, rect) < ck.w / 2:
                keepv += 1
        if keepv:
            rej.append("keepout")
        x0, y0, x1, y1 = ck.bbox
        if any(not (x0 + ck.gap <= p[0] <= x1 - ck.gap and y0 + ck.gap <= p[1] <= y1 - ck.gap) for p in (a, b)):
            edgev += 1
        for e in ck.edges:
            if L.seg_seg(a, b, (e[0], e[1]), (e[2], e[3])) < ck.gap:
                edgev += 1
        if edgev:
            rej.append("edge")
        M = ck.w + ck.c
        for c, e, onet in ck.kept.near(ly, a[0], a[1], b[0], b[1], M):
            if onet != net and L.seg_seg(a, b, c, e) < M - 1e-6:
                clv += 1
        if clv:
            rej.append("clear_other_net")
        if any(k in over for k in seg_cross[i]):
            rej.append("over_cap")
        # corridor: share of the segment's samples inside the net's corridor cells
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        ns = max(1, int(L_ / (grid.cell / 8)) + 1)
        cc = net_cells.get(net, set())
        dil = {(x + dx, y + dy) for x, y in cc for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        ins = indil = 0
        for k in range(ns + 1):
            t = k / ns
            c = grid.cell_of(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            ins += c in cc
            indil += c in dil
        in_len["in"] += s[7] * ins / (ns + 1)
        in_len["dil"] += s[7] * indil / (ns + 1)
        in_len["tot"] += s[7]
        if ins < 0.5 * (ns + 1):
            rej.append("outside_corridor")
        segs_n["segments"] += 1
        for t in rej:
            anyc[t] += 1
            net_any[t].add(net)
        if rej:
            first[rej[0]] += 1
            net_first[rej[0]].add(net)
            segs_n["rejected"] += 1
    # vias of the designer on bus nets vs the core's via dims
    vdia = (st.get("via_dims") or (0.6, 0.3))[0]
    vias_n = vias_big = 0
    for t in designer.GetTracks():
        if t.GetClass() == "PCB_VIA" and t.GetNetname() in bus:
            vias_n += 1
            vias_big += t.GetWidth() / NM > vdia + 1e-6
    lr = dict(st.get("left_reasons") or {})
    res = dict(board=board, bus_nets=len(bus), segments=segs_n["segments"], rejected_segments=segs_n["rejected"],
               core=dict(w=ck.w, c=ck.c, pitch=cap["pitch"], cell=grid.cell, via_dia=vdia, layers=grid.layers),
               ribbons=len(rb), placed=len(r["placed"]), left_groups=len(r["left"]),
               bus_nets_in_ribbon=sum(1 for n in bus if n in net_state),
               bus_nets_in_placed_ribbon=sum(1 for n in bus if net_state.get(n) == "placed"),
               seg_first={t: first[t] for t in TESTS}, seg_any={t: anyc[t] for t in TESTS},
               net_first={t: len(net_first[t]) for t in TESTS}, net_any={t: len(net_any[t]) for t in TESTS},
               nets_rejected=len(set().union(*net_any.values())) if net_any else 0,
               over_cap_sides=len(over), crossed_sides=len(cross),
               corridor_share_in=round(in_len["in"] / max(in_len["tot"], 1e-9), 3),
               corridor_share_dilated=round(in_len["dil"] / max(in_len["tot"], 1e-9), 3),
               designer_vias=vias_n, designer_vias_bigger_than_core=vias_big,
               core_laid_conns=st.get("core_conns"), left_reasons=lr, walls_off=st.get("walls_off"))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{board}.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    for b in sys.argv[1:]:
        r = run(b)
        print("E087", b, "nets", r["bus_nets"], "rej_nets", r["nets_rejected"], "net_any", r["net_any"],
              "corr", r["corridor_share_in"], r["corridor_share_dilated"], flush=True)
