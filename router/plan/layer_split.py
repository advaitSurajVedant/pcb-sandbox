"""E080: split the starter's straight connections onto F.Cu / B.Cu so few cross, then class each net:
"F" / "B" (all its connections sit on one layer, none crosses another net's there, all its pads reach that layer)
or "crossed" (the rest: left to Router v40). Copied from tools/autopsy.py crossings() (local search), kept
here so the router does not import tools/."""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

_A = None


def _autopsy():
    global _A
    if _A is None:
        p = Path(__file__).resolve().parents[2] / "tools" / "autopsy.py"
        spec = importlib.util.spec_from_file_location("autopsy_tool", p)
        _A = importlib.util.module_from_spec(spec)
        sys.modules["autopsy_tool"] = _A
        spec.loader.exec_module(_A)
    return _A


def split(segs, budget_s: float = 30.0, seed_col=None):
    """segs: [x1,y1,x2,y2,net]. Returns (col list of 0/1, adjacency sets)."""
    A = _autopsy()
    t_end = time.time() + budget_s
    n = len(segs)
    cell, grid = 5.0, {}
    for i, s in enumerate(segs):
        for gx in range(int(min(s[0], s[2]) // cell), int(max(s[0], s[2]) // cell) + 1):
            for gy in range(int(min(s[1], s[3]) // cell), int(max(s[1], s[3]) // cell) + 1):
                grid.setdefault((gx, gy), []).append(i)
    adj = [set() for _ in range(n)]
    for ids in grid.values():
        if time.time() > t_end:
            break
        for a in range(len(ids)):
            for b in range(a + 1, len(ids)):
                i, j = ids[a], ids[b]
                if segs[i][4] != segs[j][4] and j not in adj[i] and A._seg_cross(segs[i], segs[j]):
                    adj[i].add(j)
                    adj[j].add(i)
    col = [-1] * n
    for s in range(n):
        if col[s] >= 0:
            continue
        col[s] = 0
        q = [s]
        while q:
            u = q.pop()
            for v in adj[u]:
                if col[v] < 0:
                    col[v] = 1 - col[u]
                    q.append(v)
    for _ in range(30):
        moved = 0
        for u in range(n):
            if sum(1 for v in adj[u] if col[v] == col[u]) * 2 > len(adj[u]):
                col[u] = 1 - col[u]
                moved += 1
        if not moved:
            break
    return col, adj


def split_nets(segs, reach, budget_s: float = 30.0, seed: int = 0):
    """Net-level mode: one layer per whole net. Returns (col list per segment, adj). The crossing local search runs on
    nets (weight = number of crossing segment pairs between two nets); a net whose pads reach one layer only is fixed."""
    import random
    _, adj = split(segs, budget_s)
    nets = sorted({s[4] for s in segs})
    w = {n: {} for n in nets}
    for i, js in enumerate(adj):
        for j in js:
            a, b2 = segs[i][4], segs[j][4]
            w[a][b2] = w[a].get(b2, 0) + 1
    fixed = {}
    for n in nets:
        m = reach.get(n, 3)
        if m == 1:
            fixed[n] = 0
        elif m == 2:
            fixed[n] = 1
    rng = random.Random(seed)
    col = {n: fixed.get(n, rng.randint(0, 1)) for n in nets}
    t_end = time.time() + budget_s
    for _ in range(200):
        moved = 0
        order = nets[:]
        rng.shuffle(order)
        for n in order:
            if n in fixed:
                continue
            same = sum(c for m2, c in w[n].items() if col[m2] == col[n])
            other = sum(c for m2, c in w[n].items() if col[m2] != col[n])
            if same > other:
                col[n] = 1 - col[n]
                moved += 1
        if not moved or time.time() > t_end:
            break
    return [col[s[4]] for s in segs], adj


def classify(board_path, budget_s: float = 30.0, mode: str = "conn") -> dict:
    """{"nets": {net: "F"|"B"|"crossed"}, stats...} for a starter board. mode "net": one layer per whole net."""
    A = _autopsy()
    b = A.parse_board(Path(board_path))
    segs = A.ratsnest(b, max_pads=5000)
    reach = {}  # net -> mask of layers every pad reaches
    for p in b["pads"]:
        if p[7]:
            reach[p[7]] = reach.get(p[7], 3) & p[6]
    if mode == "net":
        col, adj = split_nets(segs, reach, budget_s)
    else:
        col, adj = split(segs, budget_s)
    by_net = {}
    for i, s in enumerate(segs):
        by_net.setdefault(s[4], []).append(i)
    cls, left = {}, 0
    for net, ids in by_net.items():
        cs = {col[i] for i in ids}
        if len(cs) != 1:
            cls[net] = "crossed"  # split over both layers
            continue
        L = cs.pop()
        if not reach.get(net, 0) & (1 << L) or any(col[j] == L for i in ids for j in adj[i]):
            cls[net] = "crossed"
        else:
            cls[net] = "B" if L else "F"
    for i in range(len(segs)):
        for j in adj[i]:
            if j > i and col[i] == col[j]:
                left += 1
    cnt = {k: sum(1 for v in cls.values() if v == k) for k in ("F", "B", "crossed")}
    conn = {k: sum(len(by_net[n]) for n, v in cls.items() if v == k) for k in ("F", "B", "crossed")}
    return {"nets": {b["nets"][n]: v for n, v in cls.items()}, "net_count": cnt, "connections": conn, "total_connections": len(segs),
            "crossings_left_on_layer": left}


def main(argv):
    r = classify(argv[1])
    out = Path(argv[2]) if len(argv) > 2 else None
    if out:
        out.write_text(json.dumps(r))
    print(json.dumps({k: v for k, v in r.items() if k != "nets"}))


if __name__ == "__main__":
    main(sys.argv)
