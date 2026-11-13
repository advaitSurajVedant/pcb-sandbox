"""E322 s3: hand per-wire trunk copper (chain_trunk lay) to the route run as fixed copper.
 /usr/bin/python3 -m router.fr_keepout.trunk_fix extract <laid.kicad_pcb> <kept.json> <kept.kicad_pcb>   (needs pcbnew)
   keeps only copper components that join >= 2 pads of their net on the layer they lie on (no stubs, no end on an SMD pad of the
   other layer); writes kept.json and a board with only those tracks.
 apply(dsn_text, kept) -> DSN with every kept segment as (wire ... (type fix));  merge: /usr/bin/python3 -m router.fr_keepout.trunk_fix merge <routed.kicad_pcb> <kept.json>
 The route run reads env E322_TRUNKS=<kept.json> (default off)."""
import json
import math
import sys


def extract(laid, kept_json, kept_board, keep_all=None):
    import os
    import pcbnew
    if keep_all is None:
        keep_all = os.environ.get("E333_KEEP_ALL") == "1"  # E333: keep every laid segment, stubs too (default off)
    b = pcbnew.LoadBoard(str(laid))
    tomm = pcbnew.ToMM
    tr = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
    pads = list(b.GetPads())
    padnet = [p.GetNetname() for p in pads]
    by = {}
    for t in tr:
        by.setdefault((t.GetNetname(), t.GetLayer()), []).append(t)
    keep = []
    st = dict(segments=len(tr), components=0, kept_components=0, dropped_stub=0, dropped_pad_layer=0)

    def pd(p, q, r):
        dx, dy = r[0] - q[0], r[1] - q[1]
        ll = dx * dx + dy * dy
        u = 0 if ll == 0 else max(0, min(1, ((p[0] - q[0]) * dx + (p[1] - q[1]) * dy) / ll))
        return math.hypot(p[0] - q[0] - u * dx, p[1] - q[1] - u * dy)

    for (net, lay), ts in by.items():
        n = len(ts)
        par = list(range(n))

        def f(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        S = [((tomm(t.GetStart().x), tomm(t.GetStart().y)), (tomm(t.GetEnd().x), tomm(t.GetEnd().y)), tomm(t.GetWidth())) for t in ts]
        for i in range(n):
            for j in range(i + 1, n):
                if any(pd(p, S[j][0], S[j][1]) < 0.002 for p in S[i][:2]) or any(pd(p, S[i][0], S[i][1]) < 0.002 for p in S[j][:2]):
                    par[f(i)] = f(j)
        comps = {}
        for i in range(n):
            comps.setdefault(f(i), []).append(i)
        for ids in comps.values():
            st["components"] += 1
            touch, other = set(), set()
            for i in ids:
                for p in S[i][:2]:
                    v = pcbnew.VECTOR2I(int(round(p[0] * 1e6)), int(round(p[1] * 1e6)))
                    for k, pad in enumerate(pads):
                        if padnet[k] == net and pad.HitTest(v):
                            (touch if pad.IsOnLayer(lay) else other).add(k)
            if len(touch) >= 2 or keep_all:
                st["kept_components"] += 1
                for i in ids:
                    keep.append(dict(net=net, layer=b.GetLayerName(lay), w=S[i][2], a=S[i][0], b=S[i][1]))
            elif other:
                st["dropped_pad_layer"] += 1
            else:
                st["dropped_stub"] += 1
    st.update(kept_segments=len(keep), kept_nets=len({e["net"] for e in keep}))
    json.dump(dict(stats=st, segments=keep), open(kept_json, "w"))
    kset = {(e["net"], e["layer"], tuple(round(x, 4) for x in e["a"]), tuple(round(x, 4) for x in e["b"])) for e in keep}
    for t in tr:
        key = (t.GetNetname(), b.GetLayerName(t.GetLayer()), (round(tomm(t.GetStart().x), 4), round(tomm(t.GetStart().y), 4)),
               (round(tomm(t.GetEnd().x), 4), round(tomm(t.GetEnd().y), 4)))
        if key not in kset:
            b.Remove(t)
    pcbnew.SaveBoard(str(kept_board), b)
    print(json.dumps(st))


def board_key(pcb):
    """E329: 16 hex of sha1 over the sorted (reference, x, y) of every footprint: the same for a board and its prepared input."""
    import hashlib
    import re
    s = open(pcb, encoding="utf-8", errors="replace").read()
    items = []
    for ch in re.split(r"\n\s*\(footprint ", s)[1:]:
        m = re.search(r"\(at ([-\d.]+) ([-\d.]+)", ch)
        r = re.search(r'\(property "Reference" "([^"]*)"', ch) or re.search(r'\(fp_text reference "?([^"\s)]*)', ch)
        if m and r:
            items.append("%s|%s|%s" % (r.group(1), m.group(1), m.group(2)))
    return hashlib.sha1("\n".join(sorted(items)).encode()).hexdigest()[:16]


def plan_for(pcb, work=None, budget_s=600.0):
    """Path of the trunk plan for this board or None. E322_TRUNKS (explicit file) wins; else PCB_E329=1 looks up
    data/trunks/<board_key>.json in the repo (its "board_key" must match) and makes the wires movable (E329_TRUNK_TYPE normal)."""
    import os
    from pathlib import Path
    if os.environ.get("E322_TRUNKS"):
        return os.environ["E322_TRUNKS"]
    if os.environ.get("PCB_E329") != "1":
        return None
    if os.environ.get("PCB_E530_NOTRUNK") == "1":  # E530 (v70): no stored trunk plan -> no trunk wire laid before Freerouting
        return None
    if os.environ.get("PCB_E383") == "1":  # E383 (default off): stored plan + via rows for buses whose layer is blocked
        base = _stored(pcb, work, budget_s)
        from router.fr_keepout import via_row
        import tempfile
        os.environ.setdefault("E329_TRUNK_TYPE", "normal")
        return via_row.augment(pcb, base, work if work is not None else tempfile.mkdtemp(prefix="e383-"))
    return _stored(pcb, work, budget_s)


def _stored(pcb, work, budget_s):
    import os
    from pathlib import Path
    if int(os.environ.get("PCB_E369_K", "0") or 0) >= 2 and work is not None:  # E369 s6: plan made now, best of K variants (default off)
        from router.fr_keepout import plan_live
        os.environ.setdefault("E329_TRUNK_TYPE", "normal")
        return plan_live.make(pcb, work, budget_s)
    root = Path(__file__).resolve().parents[2]
    d = os.environ.get("E329_PLAN_DIR") or str(root / "data/trunks-v62")  # v62: S-shape lay plans (v61 plans stay in data/trunks: E329_PLAN_DIR)
    f = Path(d) / (board_key(pcb) + ".json")
    if not f.exists() or json.loads(f.read_text()).get("board_key") != f.stem:
        return None
    os.environ.setdefault("E329_TRUNK_TYPE", "normal")
    if os.environ.get("PCB_E417_CUT"):  # E417: drop only the listed blocker runs
        from router.fr_keepout import trunk_cut
        return trunk_cut.apply_list(str(f))
    if os.environ.get("PCB_E398_CUT"):  # E398: drop the most-crossed runs (router/fr_keepout/trunk_cut.py)
        from router.fr_keepout import trunk_cut
        return trunk_cut.apply(str(f), pcb)
    return str(f)


def apply(text, kept):
    """DSN text + kept segments -> (DSN with fixed wires, info). um, y flipped (as lane_ribbon)."""
    from router.fr_keepout import staged, ribbon_standin
    toks = staged.net_tokens(text)
    um = lambda v: str(int(round(v * 1000)))
    out, miss = [], 0
    import os
    ty = os.environ.get("E329_TRUNK_TYPE", "fix")  # E329: fix (default) | normal (arm U, no type) | shove_fix (arm S)
    tys = "" if ty == "normal" else "(type %s)" % ty
    for e in kept.get("vias", []):  # E383: planned via rows, movable like the trunks
        tok = toks.get(e["net"])
        if not tok:
            miss += 1
            continue
        from router.fr_keepout import lane_ribbon
        out.append("    (via %s %s %s (net %s)%s)" % (lane_ribbon._via_name(text, e["dia"]), um(e["x"]), um(-e["y"]), tok,
                                                   tys if "type" not in e else ("" if e["type"] == "normal" else "(type %s)" % e["type"])))  # E478: per-via type
    nv = len(out)
    for e in kept["segments"]:
        tok = toks.get(e["net"])
        if not tok:
            miss += 1
            continue
        sty = tys if "type" not in e else ("" if e["type"] == "normal" else "(type %s)" % e["type"])  # E477: per-wire type (default: the global one)
        out.append("    (wire (path %s %d  %s %s  %s %s)(net %s)%s)" % (
            ribbon_standin.dsn_layer(text, e["layer"]), int(round(e["w"] * 1000)), um(e["a"][0]), um(-e["a"][1]),
            um(e["b"][0]), um(-e["b"][1]), tok, sty))
    res = staged.with_wiring(text, "\n".join(out) + "\n")
    info = dict(wires=len(out) - nv, vias=nv, no_net_token=miss)
    if os.environ.get("PCB_E394", "1") != "0":  # E394: ends exactly on pad centres, no end on a pad without its layer (default on)
        from router.fr_keepout.snap_ends import snap_dsn
        res, info["snap"] = snap_dsn(res)
    return res, info


def merge(routed, kept_json):
    import os
    import pcbnew
    b = pcbnew.LoadBoard(str(routed))
    k = json.load(open(kept_json))
    n = 0
    for e in k["segments"]:
        if os.environ.get("E477_MIXED") == "1" and e.get("type") != "fix":  # E477: only the wires sent fixed are missing from FR's result
            continue
        net = b.FindNet(e["net"])
        if net is None:
            continue
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(int(round(e["a"][0] * 1e6)), int(round(e["a"][1] * 1e6))))
        t.SetEnd(pcbnew.VECTOR2I(int(round(e["b"][0] * 1e6)), int(round(e["b"][1] * 1e6))))
        t.SetWidth(int(round(e["w"] * 1e6)))
        t.SetLayer(b.GetLayerID(e["layer"]))
        t.SetNet(net)
        b.Add(t)
        n += 1
    nvia = 0
    if os.environ.get("E477_MIXED") == "1":  # E478: fixed planned vias are missing from FR's result too
        for e in k.get("vias", []):
            if e.get("type") != "fix":
                continue
            net = b.FindNet(e["net"])
            if net is None:
                continue
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(int(round(e["x"] * 1e6)), int(round(e["y"] * 1e6))))
            v.SetWidth(int(round(e["dia"] * 1e6)))
            v.SetDrill(int(round(e.get("drill", 0.5) * 1e6)))
            v.SetNet(net)
            b.Add(v)
            nvia += 1
    pcbnew.SaveBoard(str(routed), b)
    print(json.dumps(dict(merged=n, vias=nvia)))


if __name__ == "__main__":
    {"extract": lambda a: extract(*a), "merge": lambda a: merge(*a)}[sys.argv[1]](sys.argv[2:])
