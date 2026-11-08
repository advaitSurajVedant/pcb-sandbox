import re
p='router/fr_keepout/corridors.py'
s=open(p).read()
s=s.replace('import heapq\n','''import heapq
import os

E448 = os.environ.get("PCB_E448", "") == "1"   # E448 (default off): a ribbon passes a pin row one trunk per gap
E448_R = 3   # collinear sides each way whose free room is pooled


def _window(kind, layer, sx, sy):
    if kind == "h":
        return [(kind, layer, sx, sy + k) for k in range(-E448_R, E448_R + 1)]
    return [(kind, layer, sx + k, sy) for k in range(-E448_R, E448_R + 1)]


def room(grid, used, key, need):
    """True when the side, or (E448) the side with its collinear neighbours pooled, has `need` lanes left."""
    if grid.capacity(*key) - used.get(key, 0) >= need:
        return True
    if not E448:
        return False
    return sum(max(0, grid.capacity(*k) - used.get(k, 0)) for k in _window(*key)) >= need


def take(grid, used, key, need):
    """Charge `need` lanes to the side; when it is short (E448) the rest goes to neighbours with room, one per gap."""
    free = max(0, grid.capacity(*key) - used.get(key, 0))
    first = min(free, need) if E448 else need
    used[key] = used.get(key, 0) + first
    left = need - first
    for k in _window(*key) if left > 0 else ():
        if k == key:
            continue
        f = max(0, grid.capacity(*k) - used.get(k, 0))
        t = min(f, left)
        if t:
            used[k] = used.get(k, 0) + t
            left -= t
''',1)
s=s.replace('''            if grid.capacity(kind, layer, sx, sy) - used.get(key, 0) < need:
                continue
            nd = d + 1''','''            if not room(grid, used, key, need):
                continue
            nd = d + 1''')
s=s.replace('''        for k in sides:
            used[k] = used.get(k, 0) + need
''','''        for k in sides:
            take(grid, used, k, need)
''')
open(p,'w').write(s)
p='router/bundle_core/corridor.py'
s=open(p).read()
s=s.replace('''            if grid.capacity(kind, layer, sx, sy) - used.get(key, 0) < need:
                continue
            v = (jx, jy)
            nd = d + cost(v)''','''            if not corridors.room(grid, used, key, need):
                continue
            v = (jx, jy)
            nd = d + cost(v)''')
s=s.replace('''        for k in sides:
            used[k] = used.get(k, 0) + need
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})
    return {"placed": placed, "left": left, "used": used}


def _oracle''','''        for k in sides:
            corridors.take(grid, used, k, need)
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})
    return {"placed": placed, "left": left, "used": used}


def _oracle''')
open(p,'w').write(s)
