"""E059 step 3: reachability of the connections the core hands to Freerouting.

`reachable` is the core's own grid search (stubs.stub / stubs.route2) for one wire between a connection's ends with
the core's copper as obstacles. E061 (free spaces) reuses it. `yield_walls` runs it for every connection the core
does not keep and yields (hands to Freerouting whole) the bundles whose copper walls one off."""
import time

from . import draw, model, stubs


def reachable(ck, ix, c, via):
    """True when one wire (one layer, or two with vias) joins c's ends round the copper held in ck."""
    return draw._probe(ck, ix, c, via, half=False) is not None


def bundle_of(rb, cid):
    for g in rb:
        if cid in g["conns"]:
            return g
    return None


def yield_walls(d, rb, lanes, vias, via_owner, conns, max_s=60.0):
    """lanes/vias/via_owner are edited in place. Returns the set of connection ids yielded (whole bundles).
    For each connection not kept by the core: if it has no path round the core's copper but has one without it, the
    bundle whose lane sits nearest to its ends on that free path is yielded, then it is checked again, until it has a
    path or the free path touches no bundle. Repeats over all connections until nothing changes."""
    t_end = time.monotonic() + max_s
    ck = model.Checker(d)
    ix = stubs.Index(ck)
    free = model.Checker(d)
    free.vias = []
    via = d.get("via")
    yielded = set()
    rebuilt = lambda: draw._rebuild(d, ck, lanes, vias, via_owner)
    rebuilt()
    changed = True
    while changed and time.monotonic() < t_end:
        changed = False
        kept = {ln["conn"] for ln in lanes}
        for c in sorted((c for c in conns if c["id"] not in kept), key=draw._len):
            if time.monotonic() > t_end:
                break
            if reachable(ck, ix, c, via):
                continue
            res = draw._probe(free, ix, c, via, half=False)
            if not res:
                continue  # blocked by more than the core's copper: not ours to fix
            while True:
                hit = draw._hit_conns(c, res[0], res[1], lanes, vias, via_owner, ck, set(), via)
                if not hit:
                    break
                g = bundle_of(rb, min(hit, key=lambda k: hit[k]))
                drop = set(g["conns"]) if g else {min(hit, key=lambda k: hit[k])}
                lanes[:] = [ln for ln in lanes if ln["conn"] not in drop]
                keep_i = [i for i, o in enumerate(via_owner) if o not in drop]
                vias[:] = [vias[i] for i in keep_i]
                via_owner[:] = [via_owner[i] for i in keep_i]
                yielded |= drop
                changed = True
                rebuilt()
                if reachable(ck, ix, c, via):
                    break
    return yielded
