"""Core step 1: plan and draw ribbons on a board. plan(board_path) -> (lanes, stats) (needs pcbnew)."""
import time
from pathlib import Path

import pcbnew

from router.fr_keepout import plan_input, keepout
from . import model, ribbons, corridor, draw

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


def plan(path, required=None):
    t0 = time.monotonic()
    d = plan_input.load(path, required)
    d["conns"], skipped = same_net_conns(d["conns"], pad_nets(path))
    canon_layers(d, path)
    d["mask_mm"] = keepout.pad_to_mask_mm(path)
    d["edge_mm"] = keepout.board_minima(Path(path).with_suffix(".kicad_pro")).get("min_copper_edge_clearance", 0.0)
    mn = keepout.board_minima(Path(path).with_suffix(".kicad_pro"))
    d["via"] = model.via_dims(Path(path).with_suffix(".kicad_pro"), mn)
    pitch = model.rule_pitch(d)
    grid = model.build_grid(d)
    rb = ribbons.find_ribbons(d, pitch)
    r = corridor.search(rb, grid, d["conns"], pitch)
    lanes, st = draw.draw(d, rb, grid, r["placed"], d["conns"])
    st["via_dims"] = d["via"]
    st.update(corridors_placed=len(r["placed"]), corridors_left=len(r["left"]), conns=len(d["conns"]),
              skipped_conns=skipped, core_conns=len({ln["conn"] for ln in lanes}),
              runtime_s=int(round(time.monotonic() - t0)))
    return lanes, st
