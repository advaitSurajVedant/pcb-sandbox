p = "router/plan/layer_split.py"
s = open(p).read()
old = '''def classify(board_path, budget_s: float = 30.0) -> dict:
    """{"nets": {net: "F"|"B"|"crossed"}, stats...} for a starter board."""
    A = _autopsy()
    b = A.parse_board(Path(board_path))
    segs = A.ratsnest(b, max_pads=5000)
    col, adj = split(segs, budget_s)
    reach = {}  # net -> mask of layers every pad reaches
    for p in b["pads"]:
        if p[7]:
            reach[p[7]] = reach.get(p[7], 3) & p[6]
'''
new = '''def split_nets(segs, reach, budget_s: float = 30.0, seed: int = 0):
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
'''
assert old in s
open(p, "w").write(s.replace(old, new))
p = "router/plan/via_free.py"
s = open(p).read()
s = s.replace("cap_s: float = 120.0, info_path=None)", 'cap_s: float = 120.0, info_path=None, mode: str = "conn")')
s = s.replace("layer_split.classify(inp)", "layer_split.classify(inp, mode=mode)")
open(p, "w").write(s)
p = "scripts/e080_run.py"
s = open(p).read()
s = s.replace('b = sys.argv[1]\nd = "runs/e080/" + b',
              'b = sys.argv[1]\nmode = sys.argv[2] if len(sys.argv) > 2 else "conn"\nd = "runs/e080/" + ("" if mode == "conn" else mode + "/") + b')
s = s.replace('120, d + "/vf_info.json")', '120, d + "/vf_info.json", mode=mode)')
open(p, "w").write(s)
