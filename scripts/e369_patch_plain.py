import re
f = "router/fr_keepout/e340_replay_lay.py"
s = open(f).read()
n0 = s.count("designer_path(")
# helper after _plain definition: insert before "_LEGS = []"
helper = '''def _dpath(C, uw, p, q, P, Q, segs, vias):
    """designer path, or (E369_INPUT=1) the input-only plain path: straight P-Q on the start pad's layer, one via row beside Q if the ends differ."""
    if _os.environ.get("E369_INPUT") == "1":
        return _plain(C, uw, p, q, P, Q, [], "S")
    return designer_path(segs, vias, P, Q) if segs else None


'''
s = s.replace("_LEGS = []\n", helper + "_LEGS = []\n", 1)
s = s.replace('designer_path(sg_, ent_.get("via", []), P_, Q_) if sg_ else None', '_dpath(C, uw, p_, q_, P_, Q_, sg_, ent_.get("via", []))')
s = s.replace('designer_path(segs, ent.get("via", []), P, Q) if segs else None', '_dpath(C, uw, p, q, P, Q, segs, ent.get("via", []))')
open(f, "w").write(s)
print(n0, s.count("designer_path("), s.count("_dpath("))
f = "router/fr_keepout/lane_ribbon_lay.py"
s = open(f).read()
s = s.replace('    if ORA or _E.get("E338_REPLAY", "") or E340_ARM:\n        db_ =', '    if _E.get("E369_INPUT", "") == "1":   # E369: input board only, no designer copper\n        if ORA or _E.get("E338_REPLAY", "") or _E.get("E337_DES", ""):\n            raise RuntimeError("E369_INPUT with a designer-board setting")\n    elif ORA or _E.get("E338_REPLAY", "") or E340_ARM:\n        db_ =', 1)
open(f, "w").write(s)
