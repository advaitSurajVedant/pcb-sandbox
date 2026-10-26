"""Core step 1: plan and draw ribbons on a board. plan(board_path) -> (lanes, stats) (needs pcbnew)."""
import time
from pathlib import Path

import pcbnew

from router.fr_keepout import plan_input, keepout
from . import model, ribbons, corridor, draw, reach, spaces

NM = 1e6


boxes = []  # (x0, y0, x1, y1, net) of every pad, filled by pad_nets


def pad_nets(path):
    """(x_um, y_um) -> set of net names of pads centred there."""
    b = pcbnew.LoadBoard(str(path))
    out = {}
    boxes.clear()
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            p = pd.GetPosition()
            bb = pd.GetBoundingBox()
            boxes.append((bb.GetLeft() / NM, bb.GetTop() / NM, bb.GetRight() / NM, bb.GetBottom() / NM, pd.GetNetname()))
            out.setdefault((int(round(p.x / 1e3)), int(round(p.y / 1e3))), set()).add(pd.GetNetname())
    return out


def same_net_conns(conns, pn):
    """Drop connections whose end pads are not both on the connection's net in the board file (a lane there
    would short two nets)."""
    keep, dropped = [], 0
    for c in conns:
        ok = True
        for q in (c["a"], c["b"]):
            # stacked footprints (two nets on one centre) are left to Freerouting too
            if pn.get((int(round(q[0] * 1e3)), int(round(q[1] * 1e3))), ()) != {c["net"]}:
                ok = False
            elif any(bx[0] - 1e-3 <= q[0] <= bx[2] + 1e-3 and bx[1] - 1e-3 <= q[1] <= bx[3] + 1e-3 and bx[4] != c["net"]
                     for bx in boxes):
                ok = False  # the end sits inside another net's pad (overlapping pads): left to Freerouting
        if ok:
            keep.append(c)
        else:
            dropped += 1
    return keep, dropped


def canon_layers(d, path):
    """Boards may name the copper layers Top/Bottom (user names): map them to F.Cu/B.Cu in obstacles and keep-outs."""
    b = pcbnew.LoadBoard(str(path))
    m = {b.GetLayerName(pcbnew.F_Cu): "F.Cu", b.GetLayerName(pcbnew.B_Cu): "B.Cu"}
    fix = lambda ly: type(ly)(m.get(x, x) for x in ly) if ly else ly
    d["obstacles"] = [(r, fix(ly)) for r, ly in d["obstacles"]]
    d["keepouts"] = [(r, fix(ly)) for r, ly in d["keepouts"]]
    # pads with their own clearance (fiducials: 1 mm): grow the matching obstacle rect by the excess
    grow = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            lc = pd.GetLocalClearance()
            lc = lc.value() if hasattr(lc, "value") else lc
            if lc and lc / NM > d["clearance"] + 1e-6:
                q = pd.GetPosition()
                grow.append((q.x / NM, q.y / NM, lc / NM - d["clearance"]))
    out = []
    for r, ly in d["obstacles"]:
        ex = max([g[2] for g in grow if r[0] - 1e-3 <= g[0] <= r[2] + 1e-3 and r[1] - 1e-3 <= g[1] <= r[3] + 1e-3] or [0])
        out.append(((r[0] - ex, r[1] - ex, r[2] + ex, r[3] + ex) if ex else r, ly))
    d["obstacles"] = out
    d["grown_pads"] = len(grow)
    return m


def odd_via_nets(path):
    import json
    try:
        cl = {c["name"]: (c["via_diameter"], c["via_drill"]) for c in
              json.load(open(Path(path).with_suffix(".kicad_pro")))["net_settings"]["classes"]}
    except Exception:
        return set()
    ref = cl.get("Default")
    out = set()
    for name, ni in pcbnew.LoadBoard(str(path)).GetNetsByName().items():
        for part in str(ni.GetNetClassName()).split(","):
            if part in cl and cl[part] != ref:
                out.add(str(name))
    return out


ONLY_NETS = None  # E114: set of net names to route alone (None = all)
TRAFFIC_PLAN = False   # E074 switch (--traffic-plan): off = the corridor search above, unchanged
TRAFFIC_PLAN_S = 60.0
WALLS_OFF = True  # E059 step 3: yield bundles that wall off a connection handed to Freerouting
WHOLE_ONLY = True  # E059: a bundle with any member left open goes to Freerouting whole
import os
PER_LANE = os.environ.get("PCB_E091", "0") == "1"  # E091: a lane that failed drops alone; its ribbon keeps the rest


def whole_bundles(rb, lanes, st):
    """Keep the core copper of a ribbon only if every member connection was made; drop the rest (lanes, vias)."""
    made = {ln["conn"] for ln in lanes}
    bad = set()
    for g in rb:
        if not PER_LANE and any(c not in made for c in g["conns"]):
            bad |= set(g["conns"])
    vias, owner = st.get("vias", []), st.get("via_owner", [])
    st["vias"] = [v for v, o in zip(vias, owner) if o not in bad]
    st["via_owner"] = [o for o in owner if o not in bad]
    out = [ln for ln in lanes if ln["conn"] not in bad]
    st["whole_dropped_conns"] = len(bad & made)
    st["core_total"] = len({ln["conn"] for ln in out})
    st["ribbons_whole"] = sum(1 for g in rb if not any(c in bad for c in g["conns"]))
    return out


def plan(path, required=None, core_s=None):
    t0 = time.monotonic()
    corridor.SRC["path"] = str(path)
    d = plan_input.load(path, required)
    d["conns"], skipped = same_net_conns(d["conns"], pad_nets(path))
    # nets whose class has other via dimensions than the default (Power 1.2/1.0) are left to Freerouting
    odd = odd_via_nets(path)
    nd = [c for c in d["conns"] if c["net"] in odd]
    d["conns"] = [c for c in d["conns"] if c["net"] not in odd]
    if ONLY_NETS is not None:  # E114 (measuring only, default off): route only these nets
        d["conns"] = [c for c in d["conns"] if c["net"] in ONLY_NETS]
    d["deadline"] = t0 + core_s if core_s else None
    canon_layers(d, path)
    if model.OWN_CLASSES:  # E088: worst case over the nets this core routes, not over every class on the board
        nets = {c["net"] for c in d["conns"]}
        nc = {n: v for n, v in d["netcls"].items() if n in nets}
        d["netcls"] = nc
        if nc:
            d["width"] = max(v[0] for v in nc.values())
            d["clearance"] = max(v[1] for v in nc.values())
    d["mask_mm"] = keepout.pad_to_mask_mm(path)
    d["edge_mm"] = keepout.board_minima(Path(path).with_suffix(".kicad_pro")).get("min_copper_edge_clearance", 0.0)
    mn = keepout.board_minima(Path(path).with_suffix(".kicad_pro"))
    d["via"] = model.via_dims(Path(path).with_suffix(".kicad_pro"), mn)
    pitch = model.rule_pitch(d)
    grid = model.build_grid(d)
    rb = ribbons.find_ribbons(d, pitch)
    pads_ = spaces.pads_from_board(path)
    outl_ = spaces.outline_from_board(path)
    sp = spaces.Spaces(d, pads=pads_, outline=outl_)
    n0 = sp.total()
    clog = {}
    if TRAFFIC_PLAN:  # E074: bundles laid inside the traffic plan's corridors; overfull ones go to Freerouting
        from router.plan import follow
        r, pst = follow.corridors(path, d, rb, grid, pitch, TRAFFIC_PLAN_S)
        clog["traffic"] = pst
    else:
        r = corridor.search(rb, grid, d["conns"], pitch, sp if corridor.OPEN_SPACE_COST else None, clog)
    lanes, st = draw.draw(d, rb, grid, r["placed"], d["conns"], exits=nd)
    st["via_dims"] = d["via"]
    if TRAFFIC_PLAN:  # E074: no whole-bundle drop; the rest is laid one connection at a time inside the plan
        from router.plan import follow
        clog["traffic"].update(follow.lay_rest(d, lanes, st))
    elif WHOLE_ONLY:
        lanes = whole_bundles(rb, lanes, st)
    if WALLS_OFF:
        vs, ow = st.get("vias", []), st.get("via_owner", [])
        gone = reach.yield_walls(d, rb, lanes, vs, ow, list(d["conns"]) + list(nd))
        st["vias"], st["via_owner"] = vs, ow
        st["walls_off"] = len(gone)
        st["core_total"] = len({ln["conn"] for ln in lanes})
        if gone:
            lr = dict(st.get("left_reasons") or {})
            lr["walls_off"] = len(gone)
            st["left_reasons"] = lr
    sp_end = spaces.Spaces(d, pads=pads_, outline=outl_)
    for ln in lanes:
        for ly_, pl_, wd_ in ((ln["layer"], ln["poly"], ln["width"]),):
            sp_end.add_poly(pl_, ly_, wd_)
    dia = (st.get("via_dims") or (0.6, 0.3))[0]
    for v in st.get("vias", []):
        sp_end.add_via(v[0], v[1], dia)
    st["traffic"] = clog.get("traffic")
    st.update(spaces_start=n0, spaces_end=sp_end.total(), spaces_after_bundle=clog.get("after_bundle"),
              open_space_cost=bool(corridor.OPEN_SPACE_COST), spaces_c=d["clearance"], spaces_w=d["width"])
    st.update(corridors_placed=len(r["placed"]), corridors_left=len(r["left"]), conns=len(d["conns"]),
              skipped_conns=skipped, nondefault_conns=len(nd), core_conns=len({ln["conn"] for ln in lanes}),
              runtime_s=int(round(time.monotonic() - t0)))
    return lanes, st
