"""Ribbons = groups of connections of different nets that share a part (the 'share a part' rule), lanes in pin order.
WIDE (E065 step 2, off by default): connections the strict rule leaves alone are grouped again with a reach of
WIDE_MM, so a pin row heading for one cluster of parts becomes one bus."""
from router.fr_keepout import groups

WIDE = False
WIDE_MM = 4.0


def find_ribbons(d, pitch, reach_pitches=4.0):
    rb = groups.find_groups(d["conns"], pitch, reach_pitches=reach_pitches, strict=True)
    if not WIDE:
        return rb
    used = {c for g in rb for c in g["conns"]}
    rest = [c for c in d["conns"] if c["id"] not in used]
    if len(rest) < 2:
        return rb
    wide = groups.find_groups(rest, pitch, reach_pitches=max(reach_pitches, WIDE_MM / pitch), strict=True)
    return rb + wide
