p = 'router/fr_keepout/corridors.py'
s = open(p).read()
s = s.replace('''    used[key] = used.get(key, 0) + first
    left = need - first
''', '''    used[key] = used.get(key, 0) + first
    alloc = [(key, first)] if first else []
    left = need - first
''', 1)
s = s.replace('''            used[k] = used.get(k, 0) + t
            left -= t
''', '''            used[k] = used.get(k, 0) + t
            alloc.append((k, t))
            left -= t
    return alloc
''', 1)
s = s.replace('''        for k in sides:
            take(grid, used, k, need)
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})''', '''        assign = {}
        for k in sides:
            al = take(grid, used, k, need)
            if E448 and al and len(al) > 1:
                assign[k] = al   # E448: the lanes this side could not hold alone, split over its row's gaps
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides, "assign": assign})''', 1)
open(p, 'w').write(s)
