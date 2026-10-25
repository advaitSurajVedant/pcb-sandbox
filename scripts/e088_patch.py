import re
from pathlib import Path
R = Path("router/bundle_core")
m = (R / "model.py").read_text()
m = m.replace('''        if 2 * m + 0.01 > self.c:
            self.c = 2 * m + 0.01
''', '''        # E088: the mask margin raises the clearance to pads only; track-to-track keeps the rule clearance
        self.cp = max(self.c, 2 * m + 0.01) if MASK_PADS_ONLY else self.c
        if not MASK_PADS_ONLY and 2 * m + 0.01 > self.c:
            self.c = 2 * m + 0.01
            self.cp = self.c
''')
m = m.replace("max(max(self.c, 0.3), d.get", "max(max(self.cp, 0.3), d.get")
m = m.replace("    r = self.w / 2 + self.c\n    for p in poly:", "    r = self.w / 2 + self.cp\n    for p in poly:")
m = m.replace("LAYERS = [", "MASK_PADS_ONLY = True  # E088\nOWN_CLASSES = True  # E088\nLAYERS = [", 1) if "MASK_PADS_ONLY = True" not in m else m
# MASK_PADS_ONLY must be defined before Checker: put at top after imports
m = m.replace("MASK_PADS_ONLY = True  # E088\nOWN_CLASSES = True  # E088\nLAYERS = [", "LAYERS = [", 1)
m = m.replace("class Checker(_L.Checker):", "MASK_PADS_ONLY = True  # E088: mask margin only against pads\nOWN_CLASSES = True  # E088: width/clearance from the bus nets' own classes\n\n\nclass Checker(_L.Checker):", 1)
(R / "model.py").write_text(m)
s = (R / "stubs.py").read_text()
s = s.replace("rect[0] - ck.c - ck.w", "rect[0] - ck.cp - ck.w").replace("rect[2] + ck.c + ck.w", "rect[2] + ck.cp + ck.w")
s = s.replace("rect[1] - ck.c - ck.w", "rect[1] - ck.cp - ck.w").replace("rect[3] + ck.c + ck.w", "rect[3] + ck.cp + ck.w")
s = s.replace("    r = ck.w / 2 + ck.c\n    for i in ix.near(p):", "    r = ck.w / 2 + ck.cp\n    for i in ix.near(p):")
s = s.replace("    r = dia / 2 + ck.c\n    for i in ix.near(p):", "    r = dia / 2 + ck.cp\n    for i in ix.near(p):")
(R / "stubs.py").write_text(s)
c = (R / "core.py").read_text()
c = c.replace('''    canon_layers(d, path)
    d["mask_mm"]''', '''    canon_layers(d, path)
    if model.OWN_CLASSES:  # E088: worst case over the nets this core routes, not over every class on the board
        nets = {c["net"] for c in d["conns"]}
        nc = {n: v for n, v in d["netcls"].items() if n in nets}
        d["netcls"] = nc
        if nc:
            d["width"] = max(v[0] for v in nc.values())
            d["clearance"] = max(v[1] for v in nc.values())
    d["mask_mm"]''')
(R / "core.py").write_text(c)
