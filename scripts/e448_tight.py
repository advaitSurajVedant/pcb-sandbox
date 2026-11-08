p = 'router/fr_keepout/coarse_grid.py'
s = open(p).read()
s = s.replace("def add_obstacle(self, rect, layers, inflate=0.0):", "def add_obstacle(self, rect, layers, inflate=0.0, ref=None):")
for kind, iv in (("h", "ya, yb"), ("v", "xa, xb")):
    old = '''self._blk.setdefault(("%s", l, ix, iy), []).append((%s))''' % (kind, iv)
    new = old + '''
                    if ref:
                        self.refs.setdefault(("%s", l, ix, iy), set()).add(ref)''' % kind
    s = s.replace(old, new)
s = s.replace("        self._blk = {}\n", "        self._blk = {}\n        self.refs = {}   # E448: side key -> refs of the parts whose pads block it\n", 1)
s = s.replace('''        for rect, ly in d["obstacles"]:
            self.add_obstacle(rect, ly or layers, inf)''', '''        refs = d.get("obst_ref") or []
        for i, (rect, ly) in enumerate(d["obstacles"]):
            self.add_obstacle(rect, ly or layers, inf, refs[i] if i < len(refs) else None)''')
open(p, 'w').write(s)
p = 'router/fr_keepout/corridors.py'
s = open(p).read()
s = s.replace('''def room(''', '''def _row(grid, key):
    """E448: collinear sides within reach blocked by a pad of a part that also blocks `key` (one part's pin row)."""
    refs = getattr(grid, "refs", {})
    mine = refs.get(key)
    if not mine:
        return [key]
    return [k for k in _window(*key) if k == key or refs.get(k, set()).intersection(mine)]


def room(''', 1)
s = s.replace("for k in _window(*key)) >= need", "for k in _row(grid, key)) >= need")
s = s.replace("for k in _window(*key) if left > 0 else ():", "for k in _row(grid, key) if left > 0 else ():")
open(p, 'w').write(s)
