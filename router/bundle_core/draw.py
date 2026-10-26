"""Draw ribbons lane by lane at the minimum pitch (concentric corners via bisector offsets), one layer per ribbon.
Every lane is checked against pads, edge, keep-outs and the lanes already kept; illegal lanes are dropped, never
written. Pad stubs (A* on a fine lattice, see stubs.py) make a lane a full pad-to-pad connection. A second pass
routes each ribbon connection the lanes left by a direct pad-to-pad A* (the ribbon's members, nothing else)."""
from router.fr_keepout import lanes as L
import math
import time
from .model import side_mid
from . import stubs, model
from . import exits as e118
from . import vip as e119
import os

# E113: default-off switch; multiplies the node caps of the bus router's path searches (1 = today's caps)
EXP_MULT = max(1, int(os.environ.get("PCB_CORE_EXP_MULT", "1") or 1))


def _trace(c, reason):
    """E113: one JSON line per connection the direct pass could not lay (only when PCB_CORE_TRACE names a file)."""
    f = os.environ.get("PCB_CORE_TRACE")
    if f:
        import json
        with open(f, "a") as fh:
            fh.write(json.dumps({"conn": c["id"], "net": c["net"], "reason": reason, "nodes": stubs.LAST_N[0]}) + "\n")


def draw(d, ribbons, grid, placed, conns, astar_stubs=True, direct=True, free_room=True, exits=()):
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
    for ln in lanes:
        ln.setdefault("src", "ribbon")
    st["ribbons_found"] = len(ribbons)
    st["stub_fail_head"] = holder.get("fail_head", 0)
    st["stub_fail_tail"] = holder.get("fail_tail", 0)
    members = {cid for g in ribbons for cid in g["conns"]}
    if os.environ.get("PCB_E114_ALLDIRECT") == "1":  # E114 (measuring only): every connection goes to the direct pass
        members = set(by_id)
    st["ribbon_conns"] = len(members)
    st["lane_conns"] = len({ln["conn"] for ln in lanes})
    st["direct_conns"] = 0
    vias, via_owner = [], []
    for pv in st.get("padvias", ()):  # E103 (opt-in): vias beside bus pads, already in d['padvia_rects']
        vias.append((pv["via"][0], pv["via"][1], pv["net"]))
        via_owner.append(pv["conn"])
    if direct:
        ck = model.Checker(d)
        ix = stubs.Index(ck)
        for ln in lanes:
            ck.keep_lane(ln["poly"], ln["layer"], ln["net"])
        done = {ln["conn"] for ln in lanes}
        # short connections first: they block least
        todo = sorted(members - done, key=lambda c: _len(by_id[c]))
        why = {}
        ck.vias = [((v[0], v[1]), v[2]) for v in vias]
        # the direct pass gets 60% of what is left; the rest is kept for the frees_room pass
        dl_direct = (time.monotonic() + 0.6 * (d["deadline"] - time.monotonic())) if d.get("deadline") else None
        pre121, rec121 = {}, []
        if e119.ON and e119.ON121:  # E121: every sealed pad's in-pad via first, obstacles for all later tracks
            pre121 = e119.preplace(ck, ix, d, [by_id[x] for x in todo], _layer_order, rec121)
            for cid_, (P_, O_, V_, k_, ol_) in pre121.items():
                vias.append((V_[0], V_[1], by_id[cid_]["net"]))
                via_owner.append(cid_)
            st["e121_placed"] = len(pre121)
            st["e121_sealed"] = len(rec121)
            lf = os.environ.get("PCB_E119_LOG")
            if lf:
                import json
                with open(lf, "a") as fh:
                    for r_ in rec121:
                        fh.write(json.dumps(dict(r_, e121=True)) + "\n")
        for cid in todo:
            if dl_direct and time.monotonic() > dl_direct:
                why["core_time_limit"] = why.get("core_time_limit", 0) + 1
                continue
            c = by_id[cid]
            a, b = c["a"], c["b"]
            ok = False
            stubs.LAST_CAP[0] = False
            if cid in pre121:  # E121: the via is down; lay the rest from it on the other layer
                P_, O_, V_, k_, ol_ = pre121[cid]
                res = stubs.route2(ck, ix, c["net"], V_, O_, d["via"], start_layers=(ol_,))
                if not res:
                    res = stubs.route2(ck, ix, c["net"], V_, O_, d["via"], step=(ck.w + ck.c) / 2,
                                       max_exp=60000 * EXP_MULT, start_layers=(ol_,))
                if res:
                    wd = d.get("netcls", {}).get(c["net"], (d["width"],))[0]
                    for ly, pl in res[0]:
                        ck.keep_lane(pl, ly, c["net"])
                        lanes.append({"net": c["net"], "layer": ly, "poly": pl, "conn": cid, "width": wd, "src": "via"})
                    for v in res[1]:
                        ck.vias.append((v, c["net"]))
                        vias.append((v[0], v[1], c["net"]))
                        via_owner.append(cid)
                    st["via_conns"] = st.get("via_conns", 0) + 1
                    st["e121_laid"] = st.get("e121_laid", 0) + 1
                    continue
                # no path from the pre-placed via: release it (the normal routes below may still lay the net)
                ck.vias = [x for x in ck.vias if x[0] != V_]
                for i_ in range(len(vias) - 1, -1, -1):
                    if via_owner[i_] == cid and (vias[i_][0], vias[i_][1]) == tuple(V_):
                        del vias[i_]
                        del via_owner[i_]
                        break
                st["e121_dropped"] = st.get("e121_dropped", 0) + 1
                _trace(c, "e121_no_path_from_via")
            for layer in _layer_order(c["net"]):
                if not (L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer)):
                    continue
                poly = stubs.stub(ck, ix, layer, c["net"], a, b, (a, b), step=ck.w + ck.c, max_exp=12000 * EXP_MULT)
                if poly and len(poly) >= 2:
                    ck.keep_lane(poly, layer, c["net"])
                    lanes.append({"net": c["net"], "layer": layer, "poly": poly, "conn": cid, "src": "direct",
                                  "width": d.get("netcls", {}).get(c["net"], (d["width"],))[0]})
                    st["direct_conns"] += 1
                    ok = True
                    break
            if not ok and d.get("via"):
                res = stubs.route2(ck, ix, c["net"], a, b, d["via"])
                if not res:
                    res = stubs.route2(ck, ix, c["net"], a, b, d["via"], step=(ck.w + ck.c) / 2, max_exp=60000 * EXP_MULT)
                if not res and e119.ON:  # E119: a via inside the sealed pad, the rest on the other layer
                    rec119 = {}
                    r3 = e119.via_in_pad(ck, ix, d, c, _layer_order(c["net"]), rec119)
                    e119.log(c, rec119 if r3 else dict(rec119, kind="none"))
                    if r3:
                        res = (r3[0], r3[1])
                        st["e119_" + r3[2]] = st.get("e119_" + r3[2], 0) + 1
                if not res and e118.ON:  # E118: a fine-step exit from a pad the coarse lattice seals
                    r3 = e118.exit_route(ck, ix, d, c, _layer_order(c["net"]))
                    if r3:
                        res = (r3[0], r3[1])
                        st["e118_" + r3[2]] = st.get("e118_" + r3[2], 0) + 1
                if res:
                    runs, vs = res
                    wd = d.get("netcls", {}).get(c["net"], (d["width"],))[0]
                    for ly, pl in runs:
                        ck.keep_lane(pl, ly, c["net"])
                        lanes.append({"net": c["net"], "layer": ly, "poly": pl, "conn": cid, "width": wd, "src": "via"})
                    for v in vs:
                        ck.vias.append((v, c["net"]))
                        vias.append((v[0], v[1], c["net"]))
                        via_owner.append(cid)
                    st["via_conns"] = st.get("via_conns", 0) + 1
                    ok = True
            if not ok:
                both = [ly for ly in ("F.Cu", "B.Cu") if L._pad_on_layer(ck, a, ly) and L._pad_on_layer(ck, b, ly)]
                r = "no_common_layer" if not both else ("no_path_cap" if stubs.LAST_CAP[0] else "no_path_room")
                why[r] = why.get(r, 0) + 1
                _trace(c, r)
        if free_room and not (d.get("deadline") and time.monotonic() > d["deadline"]):
            todo = [c for c in conns if c["id"] not in {ln["conn"] for ln in lanes}]
            todo += list(exits)  # connections left to Freerouting: only checked that they keep a way out
            gone = frees_room(d, ck, ix, lanes, vias, via_owner, todo, by_id, st, members=members)
            fm = st.get("freed_made", 0)
            if fm:
                for k in ("no_path_room", "no_path_cap"):
                    t = min(fm, why.get(k, 0))
                    fm -= t
                    why[k] = why.get(k, 0) - t
                    if not why[k]:
                        why.pop(k)
            if gone:
                why["frees_room"] = len(gone)
                st["frees_room_dropped"] = len(gone)
        st["left_reasons"] = why
        L.Checker = model.Checker
        try:
            st["overlaps"] = L.recount(d, lanes)
        finally:
            L.Checker = old_ck
    st["vias"] = vias
    st["via_owner"] = via_owner
    _e100_dump(lanes, placed, ribbons, by_id)
    if st.get("padvias") is not None and (st.get("padvias") or st.get("padvia_refused")):
        kept = {pv["conn"] for pv in st["padvias"]}
        print("E103 padvia:", {"made": len(st["padvias"]), "conns": len(kept), "refused": st.get("padvia_refused"),
                               "dropped_lane": st.get("dropped_padvia", 0), "kept_on_pad_layer": st.get("padvia_kept_on_pad_layer", 0), "overlaps": st.get("overlaps")})
    st["padvias_n"] = len(st.pop("padvias", ()))
    st["core_total"] = len({ln["conn"] for ln in lanes})
    return lanes, st


def _len(c):
    return (c["a"][0] - c["b"][0]) ** 2 + (c["a"][1] - c["b"][1]) ** 2


def _probe(ck, ix, c, via, half=True, confine=None):
    """Path for connection c on checker ck as ([(layer, poly)], [via points]) or None (a probe: nothing is kept)."""
    a, b = c["a"], c["b"]
    for layer in _layer_order(c["net"]):
        if L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer):
            poly = stubs.stub(ck, ix, layer, c["net"], a, b, (a, b), step=ck.w + ck.c, max_exp=12000 * EXP_MULT, confine=confine)
            if poly and len(poly) >= 2:
                return [(layer, poly)], []
    if via:
        res = stubs.route2(ck, ix, c["net"], a, b, via, confine=confine)
        if not res and half:
            res = stubs.route2(ck, ix, c["net"], a, b, via, step=(ck.w + ck.c) / 2, max_exp=60000 * EXP_MULT, confine=confine)
        if res:
            return res[0], list(res[1])
    return None


def _hit_conns(c, runs, vs, lanes, vias, via_owner, ck, gone, via):
    """Connection ids of other nets whose lanes or vias sit on the path runs of c, with their distance to c's pads."""
    need = ck.w + ck.c + 1e-6
    hit = {}
    def near(pts):
        return min(math.dist(p, q) for p in pts for q in (c["a"], c["b"]))
    for ln in lanes:
        if ln["conn"] in gone or ln["net"] == c["net"]:
            continue
        lw = max(ln.get("width", ck.w), ck.w)
        for ly, pl in runs:
            if ly != ln["layer"]:
                continue
            if any(L.seg_seg(pl[i], pl[i + 1], ln["poly"][j], ln["poly"][j + 1]) < need + (lw - ck.w) / 2
                   for i in range(len(pl) - 1) for j in range(len(ln["poly"]) - 1)):
                hit[ln["conn"]] = min(hit.get(ln["conn"], 1e9), near(ln["poly"]))
                break
    for (x, y, net), cid in zip(vias, via_owner):
        if cid in gone:
            continue
        if net != c["net"] and any(math.dist((x, y), pl[i]) < (via[0] + ck.w) / 2 + ck.c for _, pl in runs for i in range(len(pl))):
            hit[cid] = min(hit.get(cid, 1e9), near([(x, y)]))
    return hit


def _rebuild(d, ck, lanes, vias, via_owner):
    """Reset ck in place to hold exactly these lanes and vias."""
    ck.kept = model.KeptDict()
    ck.vias = []
    for ln in lanes:
        ck.keep_lane(ln["poly"], ln["layer"], ln["net"])
    for v, cid in zip(vias, via_owner):
        ck.vias.append(((v[0], v[1]), v[2]))


def _add(d, ck, c, runs, vs, lanes, vias, via_owner):
    wd = d.get("netcls", {}).get(c["net"], (d["width"],))[0]
    for ly, pl in runs:
        ck.keep_lane(pl, ly, c["net"])
        lanes.append({"net": c["net"], "layer": ly, "poly": pl, "conn": c["id"], "width": wd, "src": "free"})
    for v in vs:
        ck.vias.append((v, c["net"]))
        vias.append((v[0], v[1], c["net"]))
        via_owner.append(c["id"])


def frees_room(d, ck, ix, lanes, vias, via_owner, todo, by_id=None, stat=None, max_drop=3, members=None):
    """For each connection the core does not make and cannot route round the core's lanes, find its path without
    them; drop the lanes that sit on that path, nearest to c's pads first, one at a time (at most max_drop
    connections), until c routes. c's path is kept (made); each dropped connection is re-routed round it inside the
    core; those that do not route are returned (they go to Freerouting with the reason frees_room). If c does not
    route after max_drop drops, nothing changes. Edits ck/lanes/vias in place; returns the set of handed-off ids."""
    free = model.Checker(d)
    free.vias = []
    gone = set()
    via = d.get("via")
    by_id = by_id or {}
    stat = stat if stat is not None else {}
    todo = sorted(todo, key=lambda c: _len(c))
    for c in todo:
        if d.get("deadline") and time.monotonic() > d["deadline"]:
            break
        if _probe(ck, ix, c, via, half=False):
            continue
        res = _probe(free, ix, c, via, half=False)
        if not res:
            continue
        hit = _hit_conns(c, res[0], res[1], lanes, vias, via_owner, ck, gone, via)
        order = sorted(hit, key=lambda k: hit[k])[:max_drop]
        found = None
        for k in range(1, len(order) + 1):
            drop = set(order[:k])
            keep_l = [ln for ln in lanes if ln["conn"] not in drop]
            ki = [i for i, cid in enumerate(via_owner) if cid not in drop]
            tmp = model.Checker(d)
            _rebuild(d, tmp, keep_l, [vias[i] for i in ki], [via_owner[i] for i in ki])
            r = _probe(tmp, ix, c, via, half=False)
            if r:
                found = (drop, r)
                break
            if d.get("deadline") and time.monotonic() > d["deadline"]:
                break
        if not found:
            continue
        drop, (runs, vs) = found
        ephemeral = members is not None and c["id"] not in members  # a way-out check for Freerouting: c is not kept
        lanes[:] = [ln for ln in lanes if ln["conn"] not in drop]
        ki = [i for i, cid in enumerate(via_owner) if cid not in drop]
        vias[:] = [vias[i] for i in ki]
        via_owner[:] = [via_owner[i] for i in ki]
        _rebuild(d, ck, lanes, vias, via_owner)
        _add(d, ck, c, runs, list(vs), lanes, vias, via_owner)
        stat["freed_made" if not ephemeral else "freed_exit"] = stat.get("freed_made" if not ephemeral else "freed_exit", 0) + 1
        for cid in sorted(drop):
            dc = by_id.get(cid)
            r = _probe(ck, ix, dc, via, half=True) if dc else None
            if r:
                _add(d, ck, dc, r[0], list(r[1]), lanes, vias, via_owner)
                stat["dropped_remade"] = stat.get("dropped_remade", 0) + 1
            else:
                gone.add(cid)
                stat["dropped_handed"] = stat.get("dropped_handed", 0) + 1
        if ephemeral:
            lanes[:] = [ln for ln in lanes if ln["conn"] != c["id"]]
            keep_idx = [i for i, cid in enumerate(via_owner) if cid != c["id"]]
            vias[:] = [vias[i] for i in keep_idx]
            via_owner[:] = [via_owner[i] for i in keep_idx]
            _rebuild(d, ck, lanes, vias, via_owner)
    return gone


def _e100_dump(lanes, placed, ribbons, by_id):
    """E100 (only with PCB_E100_ORACLE_LAYER=1): print the off-designer-layer length of the drawn lanes by source."""
    from . import corridor
    if not (corridor.ORACLE and corridor.SRC["path"]):
        return
    ol = corridor._oracle_layers()
    held = {}
    for p in placed:
        for cid in ribbons[p["group"]]["conns"]:
            held[cid] = p["layer"]
    tot = {}
    for ln in lanes:
        want = ol.get(ln["net"])
        pl = ln["poly"]
        n = sum(math.hypot(pl[i + 1][0] - pl[i][0], pl[i + 1][1] - pl[i][1]) for i in range(len(pl) - 1))
        h = held.get(ln["conn"])
        if want is None:
            k = "no_designer_copper"
        elif ln["layer"] == want:
            k = "on"
        elif h is not None and h != want:
            k = "off:corridor_not_" + want[:1]
        else:
            k = "off:" + ln["src"] + (":corridor_ok" if h == want else ":no_corridor")
        tot[k] = round(tot.get(k, 0.0) + n, 1)
    print("E100 offlayer:", tot)


_OL = {}
_PREF = __import__("os").environ.get("PCB_E100_PREF", "") == "1"  # tried: no gain, off


def _layer_order(net):
    """('F.Cu', 'B.Cu'), or with PCB_E100_ORACLE_LAYER=1 the designer's layer for the net first (E100, default off)."""
    from . import corridor
    if not (corridor.ORACLE and corridor.SRC["path"] and _PREF):
        return ("F.Cu", "B.Cu")
    if corridor.SRC["path"] not in _OL:
        _OL.clear()
        _OL[corridor.SRC["path"]] = corridor._oracle_layers()
    w = _OL[corridor.SRC["path"]].get(net)
    return ("B.Cu", "F.Cu") if w == "B.Cu" else ("F.Cu", "B.Cu")
