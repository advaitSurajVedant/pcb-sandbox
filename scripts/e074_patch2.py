p='router/plan/follow.py'
s=open(p).read()
s=s.replace("def corridors(path, d, rb, grid, pitch, budget_s=60.0):\n","LAST = {}  # the plan of the last corridors() call (read by lay_rest)\n\n\ndef corridors(path, d, rb, grid, pitch, budget_s=60.0):\n")
s=s.replace("    over = set(tuple(e) for e in p[\"overfull\"])\n    byn = {}","    over = set(tuple(e) for e in p[\"overfull\"])\n    LAST.clear()\n    LAST.update(m=m, p=p)\n    byn = {}")
s+='''

def lay_rest(d, lanes, st, cap_s=60.0):
    """E074 step 4: every connection of the board that the core did not lay is laid ONE AT A TIME, hardest plan edge
    first, by the core's own fine-grid search (straight/one-layer stub, else two-layer route2) confined to the tiles of
    its plan path plus one tile, pad to pad. Kept copper stays (no whole-bundle drop); a failure is left to Freerouting.
    Edits lanes and st (vias, via_owner, left_reasons, counts) in place; returns a stats dict."""
    import time
    from router.bundle_core import model, stubs, draw
    m, p = LAST["m"], LAST["p"]
    g, W, H = p["grid_obj"], p["grid"]["W"], p["grid"]["H"]
    byn = {}
    for i, q in enumerate(m["conns"]):
        byn.setdefault(q["net"], []).append((i, q))
    vias, owner = st.setdefault("vias", []), st.setdefault("via_owner", [])
    made = {ln["conn"] for ln in lanes}
    ck = model.Checker(d)
    ix = stubs.Index(ck)
    draw._rebuild(d, ck, lanes, vias, owner)
    todo, why = [], {"no_path": 0}
    for c in d["conns"]:
        if c["id"] in made:
            continue
        j = _match(c, byn)
        ch = p["conn_chunk"][j] if j is not None else None
        pa = p["paths"][ch] if ch is not None else None
        if pa is None:
            why["no_path"] += 1
            continue
        tiles = _tiles(pa, W, H) | {traffic.tile_of(g, *c["a"][:2]), traffic.tile_of(g, *c["b"][:2])}
        grown = {(x + dx, y + dy) for x, y in tiles for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        todo.append((_hard(pa, p["hist"]), c, grown))
    todo.sort(key=lambda t: -t[0])
    t0 = time.monotonic()
    laid = tried = 0
    why.update(no_fit=0, time=0)
    via = d.get("via")
    for _, c, grown in todo:
        if time.monotonic() - t0 > cap_s or (d.get("deadline") and time.monotonic() > d["deadline"]):
            why["time"] += 1
            continue
        tried += 1
        conf = lambda q, grown=grown: traffic.tile_of(g, q[0], q[1]) in grown
        r = draw._probe(ck, ix, c, via, half=True, confine=conf)
        if not r:
            why["no_fit"] += 1
            continue
        draw._add(d, ck, c, r[0], list(r[1]), lanes, vias, owner)
        laid += 1
    st["core_total"] = len({ln["conn"] for ln in lanes})
    return dict(one_by_one_todo=len(todo), one_by_one_tried=tried, one_by_one_laid=laid, one_by_one_why=why,
                one_by_one_s=round(time.monotonic() - t0, 1))
'''
open(p,'w').write(s)
p='router/bundle_core/core.py'
s=open(p).read()
s=s.replace("    if WHOLE_ONLY:\n        lanes = whole_bundles","    if TRAFFIC_PLAN:  # E074: no whole-bundle drop; the rest is laid one connection at a time inside the plan\n        from router.plan import follow\n        clog[\"traffic\"].update(follow.lay_rest(d, lanes, st))\n    elif WHOLE_ONLY:\n        lanes = whole_bundles")
open(p,'w').write(s)
