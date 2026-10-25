"""E100: the designer-layer-first order did not help (see logbook); keep it behind its own switch PCB_E100_PREF=1."""
p = "router/bundle_core/draw.py"
s = open(p).read()
s = s.replace('''    if not (corridor.ORACLE and corridor.SRC["path"]):
        return ("F.Cu", "B.Cu")
    if corridor.SRC["path"] not in _OL:''', '''    if not (corridor.ORACLE and corridor.SRC["path"] and _PREF):
        return ("F.Cu", "B.Cu")
    if corridor.SRC["path"] not in _OL:''', 1)
s = s.replace("_OL = {}\n", '_OL = {}\n_PREF = __import__("os").environ.get("PCB_E100_PREF", "") == "1"  # tried: no gain, off\n', 1)
open(p, "w").write(s)
