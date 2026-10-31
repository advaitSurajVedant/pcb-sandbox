from pathlib import Path
p = Path("router/fr_keepout/dangling.py")
s = p.read_text()
s = s.replace("""          run_drc=None) -> dict:""", """          run_drc=None, lane_keys=None) -> dict:""")
s = s.replace("""    info = {"rounds": 0, "deleted": 0, "left": None, "by_deadline": False, "s": 0.0}
""", """    info = {"rounds": 0, "deleted": 0, "left": None, "by_deadline": False, "s": 0.0, "lane_cut": 0}
""", 1)
s = s.replace("""        named = set()
        for v in rep["report"].get("violations") or []:
            if v.get("type") in TYPES and not drc._is_excluded(v):
                named |= {it["uuid"] for it in v.get("items") or [] if it.get("uuid")}
        kill = named - in_uuids - protected
""", """        named, pos = set(), {}
        for v in rep["report"].get("violations") or []:
            if v.get("type") in TYPES and not drc._is_excluded(v):
                named |= {it["uuid"] for it in v.get("items") or [] if it.get("uuid")}
                for it in v.get("items") or []:
                    if it.get("uuid") and it.get("pos"):
                        pos[it["uuid"]] = (float(it["pos"]["x"]), float(it["pos"]["y"]))
        kill = named - in_uuids - protected
        cuts = {}
        if lane_keys:  # E293: a lane segment is cut back to its last joint, never deleted past a joint
            cuts = _lane_cuts(out, kill, pos, lane_keys, info)
            kill -= set(cuts)
""")
s = s.replace("""        if not kill:
            break
        if keep_connected:""", """        if not kill and not cuts:
            break
        if keep_connected:""")
s = s.replace("""            last_round = set(kill)
        tree = sexpr.parse_file(out)
        tree[:] = [""", """            last_round = set(kill) | set(cuts)
        tree = sexpr.parse_file(out)
        for c in tree:
            u = geom.uuid_of(c) if sexpr.head(c) in geom.COPPER_KINDS else None
            if u in cuts:
                n = sexpr.find(c, cuts[u][0])
                n[1], n[2] = repr(cuts[u][1][0]), repr(cuts[u][1][1])
        tree[:] = [""")
s = s.replace("        info[\"deleted\"] += len(kill)\n", "        info[\"deleted\"] += len(kill) + len(cuts)\n")
s += '''

def _lane_cuts(out, kill, pos, lane_keys, info) -> dict:
    """{uuid: (end name, new point)} for the named lane segments that have a joint on their body. Lane segments
    with no joint stay in `kill` (nothing past a joint is lost); the open-count guard still covers them."""
    from router.fr_keepout import legalize, trim
    tree = sexpr.parse_file(out)
    nm, pads = geom.netmap(tree), geom.pads(tree)
    cuts = {}
    for c in geom.copper(tree):
        u = geom.uuid_of(c)
        if u in kill and u in pos and legalize.seg_key(c) in lane_keys:
            r = trim.plan(tree, c, pos[u], nm, pads)
            if r:
                cuts[u] = r
    info["lane_cut"] += len(cuts)
    return cuts
'''
p.write_text(s)
m = Path("router/fr_keepout/__main__.py")
t = m.read_text()
t = t.replace("""                                             keep_connected=DANGLING_KEEP)""", """                                             keep_connected=DANGLING_KEEP or LANE_KEEP_CONNECTED,
                                             lane_keys=set(legalize.LOCKED) if LANE_KEEP_CONNECTED else None)""")
t = t.replace("DANGLING_TRIM = False", "LANE_KEEP_CONNECTED = False  # E293 `--lane-keep-connected`: stub clean-up cuts lane copper at its last joint\nDANGLING_TRIM = False", 1)
m.write_text(t)
