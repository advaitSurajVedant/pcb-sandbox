"""Ribbons = groups of connections of different nets that share a part (the 'share a part' rule), lanes in pin order."""
from router.fr_keepout import groups


def find_ribbons(d, pitch, reach_pitches=4.0):
    return groups.find_groups(d["conns"], pitch, reach_pitches=reach_pitches, strict=True)
