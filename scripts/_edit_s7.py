p="router/bundle_core/draw.py"
s=open(p).read()
s=s.replace("""            todo = [c for c in conns if c["id"] in members and c["id"] not in {ln["conn"] for ln in lanes}]
            gone = frees_room(d, ck, ix, lanes, vias, via_owner, todo, by_id, st)""","""            todo = [c for c in conns if c["id"] not in {ln["conn"] for ln in lanes}]
            gone = frees_room(d, ck, ix, lanes, vias, via_owner, todo, by_id, st, members=members)""")
s=s.replace("def frees_room(d, ck, ix, lanes, vias, via_owner, todo, by_id=None, stat=None, max_drop=3):",
"def frees_room(d, ck, ix, lanes, vias, via_owner, todo, by_id=None, stat=None, max_drop=3, members=None):")
s=s.replace("""        drop, (runs, vs) = found
        lanes[:] =""","""        drop, (runs, vs) = found
        ephemeral = members is not None and c["id"] not in members  # a way-out check for Freerouting: c is not kept
        lanes[:] =""")
s=s.replace("""        stat["freed_made"] = stat.get("freed_made", 0) + 1
        for cid in sorted(drop):""","""        stat["freed_made" if not ephemeral else "freed_exit"] = stat.get("freed_made" if not ephemeral else "freed_exit", 0) + 1
        for cid in sorted(drop):""")
s+="""
    if members is not None:
        # exits kept open for Freerouting: remove the probe paths of connections that are not the core's
        eph = {c["id"] for c in todo} - set(members)
        mine = {ln["conn"] for ln in lanes}
        if eph & mine:
            keep_idx = [i for i, cid in enumerate(via_owner) if cid not in eph]
            vias[:] = [vias[i] for i in keep_idx]
            via_owner[:] = [via_owner[i] for i in keep_idx]
            lanes[:] = [ln for ln in lanes if ln["conn"] not in eph]
            _rebuild(d, ck, lanes, vias, via_owner)
    return gone
"""
open(p,"w").write(s)
