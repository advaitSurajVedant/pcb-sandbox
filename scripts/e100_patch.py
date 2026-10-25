"""One-off: apply the E100 oracle-layer switch to router/bundle_core/corridor.py and core.py."""
p = 'router/bundle_core/corridor.py'
t = open(p).read()
t = t.replace('''_pen = {}
''', '''_pen = {}
ORACLE = os.environ.get("PCB_E100_ORACLE_LAYER", "") == "1"  # E100 (default off): each bus on the designer's layer
SRC = {"path": ""}   # set by core.plan: the input board path (designer copper = sibling ../arm1/input.kicad_pcb)
''', 1)
new = r'''def _oracle_layers():
    """{net name: layer carrying most of the designer's track length for it}, from the arm1 board beside the input."""
    import re
    from pathlib import Path
    f = Path(SRC["path"]).parent.parent / "arm1" / "input.kicad_pcb"
    t = f.read_text()
    nets = {int(m.group(1)): m.group(2) for m in re.finditer(r'\n\t\(net (\d+) "([^"]*)"\)', t)}
    acc = {}
    for m in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*'
                         r'\(width [\d.]+\)\s*\(layer "([^"]+)"\)\s*\(net (\d+)\)', t):
        x1, y1, x2, y2, ly, n = m.groups()
        ln = ((float(x1) - float(x2)) ** 2 + (float(y1) - float(y2)) ** 2) ** 0.5
        d = acc.setdefault(nets.get(int(n), "?"), {})
        d[ly] = d.get(ly, 0.0) + ln
    return {n: max(d, key=d.get) for n, d in acc.items()}


def _place_oracle(groups, grid, conns):
    """corridors.place_corridors (shortest path, cheaper layer) with the layer fixed to the designer's majority layer
    of the group's nets; groups with no designer copper keep the free choice."""
    by_id = {c["id"]: c for c in conns}
    ol = _oracle_layers()
    used, placed, left = {}, [], []
    stat = {"forced": 0, "free": 0}
    for i in sorted(range(len(groups)), key=lambda i: -len(groups[i]["conns"])):
        g = groups[i]
        need = len(g["conns"])
        a, b = corridors._ends(g, by_id)
        s, t = grid.cell_of(*a), grid.cell_of(*b)
        votes = {}
        for c in g["conns"]:
            ly = ol.get(by_id[c]["net"])
            if ly:
                votes[ly] = votes.get(ly, 0) + 1
        want = max(votes, key=votes.get) if votes else None
        layers = [want] if want in grid.layers else list(grid.layers)
        stat["forced" if want in grid.layers else "free"] += 1
        best = None
        for layer in layers:
            r = (0, []) if s == t else corridors._astar(grid, used, layer, need, s, t)
            if r is not None and (best is None or r[0] < best[0]):
                best = (r[0], layer, r[1])
        if best is None:
            left.append(i)
            continue
        _, layer, sides = best
        for k in sides:
            used[k] = used.get(k, 0) + need
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})
    print("E100 oracle layer:", stat, "left", len(left))
    return {"placed": placed, "left": left, "used": used}


def search(ribbons'''
t = t.replace('def search(ribbons', new, 1)
t = t.replace('    if PEN_FILE and PEN_W > 0 and not OPEN', '''    if ORACLE and SRC["path"]:
        return _place_oracle(ribbons, grid, conns)
    if PEN_FILE and PEN_W > 0 and not OPEN''', 1)
open(p, 'w').write(t)
p = 'router/bundle_core/core.py'
t = open(p).read()
t = t.replace('''    t0 = time.monotonic()
    d = plan_input.load(path, required)''', '''    t0 = time.monotonic()
    corridor.SRC["path"] = str(path)
    d = plan_input.load(path, required)''', 1)
open(p, 'w').write(t)
