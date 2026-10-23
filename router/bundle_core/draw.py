"""Draw ribbons lane by lane at the minimum pitch (concentric corners via bisector offsets), one layer per ribbon.
Every lane is checked against pads, edge, keep-outs and the lanes already kept; illegal lanes are dropped, never
written. Pad stubs (A* on a fine lattice, see stubs.py) make a lane a full pad-to-pad connection. A second pass
routes each ribbon connection the lanes left by a direct pad-to-pad A* (the ribbon's members, nothing else)."""
from router.fr_keepout import lanes as L
import time
from .model import side_mid
from . import stubs, model


def draw(d, ribbons, grid, placed, conns, astar_stubs=True, direct=True):
    by_id = {c["id"]: c for c in conns}
    holder = {}
    old, old_ck = L._pad_to_pad, L.Checker
    L.Checker = model.Checker
    if astar_stubs:
        L._pad_to_pad = stubs.make_pad_to_pad(holder)
    try:
        lanes, st = L.draw_lanes(d, ribbons, grid, placed, by_id, side_mid)
    finally:
        L._pad_to_pad = old
        L.Checker = old_ck
    st["ribbons_found"] = len(ribbons)
    st["stub_fail_head"] = holder.get("fail_head", 0)
    st["stub_fail_tail"] = holder.get("fail_tail", 0)
    members = {cid for g in ribbons for cid in g["conns"]}
    st["ribbon_conns"] = len(members)
    st["lane_conns"] = len({ln["conn"] for ln in lanes})
    st["direct_conns"] = 0
    vias = []
    if direct:
        ck = model.Checker(d)
        ix = stubs.Index(ck)
        for ln in lanes:
            ck.keep_lane(ln["poly"], ln["layer"], ln["net"])
        done = {ln["conn"] for ln in lanes}
        # short connections first: they block least
        todo = sorted(members - done, key=lambda c: _len(by_id[c]))
        why = {}
        ck.vias = []
        for cid in todo:
            if d.get("deadline") and time.monotonic() > d["deadline"]:
                why["core_time_limit"] = why.get("core_time_limit", 0) + 1
                continue
            c = by_id[cid]
            a, b = c["a"], c["b"]
            ok = False
            for layer in ("F.Cu", "B.Cu"):
                if not (L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer)):
                    continue
                poly = stubs.stub(ck, ix, layer, c["net"], a, b, (a, b), step=ck.w + ck.c, max_exp=12000)
                if poly and len(poly) >= 2:
                    ck.keep_lane(poly, layer, c["net"])
                    lanes.append({"net": c["net"], "layer": layer, "poly": poly, "conn": cid,
                                  "width": d.get("netcls", {}).get(c["net"], (d["width"],))[0]})
                    st["direct_conns"] += 1
                    ok = True
                    break
            if not ok and d.get("via"):
                res = stubs.route2(ck, ix, c["net"], a, b, d["via"])
                if not res:
                    res = stubs.route2(ck, ix, c["net"], a, b, d["via"], step=(ck.w + ck.c) / 2, max_exp=60000)
                if res:
                    runs, vs = res
                    wd = d.get("netcls", {}).get(c["net"], (d["width"],))[0]
                    for ly, pl in runs:
                        ck.keep_lane(pl, ly, c["net"])
                        lanes.append({"net": c["net"], "layer": ly, "poly": pl, "conn": cid, "width": wd})
                    for v in vs:
                        ck.vias.append((v, c["net"]))
                        vias.append((v[0], v[1], c["net"]))
                    st["via_conns"] = st.get("via_conns", 0) + 1
                    ok = True
            if not ok:
                both = [ly for ly in ("F.Cu", "B.Cu") if L._pad_on_layer(ck, a, ly) and L._pad_on_layer(ck, b, ly)]
                r = "no_common_layer" if not both else "no_direct_path"
                why[r] = why.get(r, 0) + 1
        st["left_reasons"] = why
        L.Checker = model.Checker
        try:
            st["overlaps"] = L.recount(d, lanes)
        finally:
            L.Checker = old_ck
    st["vias"] = vias
    st["core_total"] = len({ln["conn"] for ln in lanes})
    return lanes, st


def _len(c):
    return (c["a"][0] - c["b"][0]) ** 2 + (c["a"][1] - c["b"][1]) ** 2
