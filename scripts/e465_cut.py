"""E465 s1 part 1: where today's chain_trunk copper (data/trunks-v62 cache) stops short, per set. Dangling = a copper end that is not on
a pad of its own net and not on another segment of it; cause = nearest thing within 0.8 mm: foreign pad / other net's trunk / edge / nothing."""
import sys, math, json, collections
sys.path.insert(0, ".")
import pcbnew
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
board = pcbnew.LoadBoard(R + "input.kicad_pcb")
tomm = pcbnew.ToMM
cache = json.load(open("data/trunks-v62/c82febb9497cd46e.json"))["segments"]
tab = json.load(open("runs/builder/e463/table.json"))["1_cache"]["sets"]
lay = json.load(open("runs/builder/e465/table.json"))
names = {}
for n in board.GetNetInfo().NetsByName():
    names[str(n)] = board.GetNetInfo().GetNetItem(str(n)).GetNetCode()
pads = [(p, p.GetNetCode(), tomm(p.GetPosition().x), tomm(p.GetPosition().y)) for p in board.GetPads()]
SETS = {"J5-RN5": ("J5", "RN5"), "J6-U2": ("J6", "U2"), "RN5-U6": ("RN5", "U6"), "J5-U6": ("J5", "U6"), "U1-U2": ("U1", "U2")}
# nets per set from the bundles
spec_nets = collections.defaultdict(set)
import importlib.util
spec = importlib.util.spec_from_file_location("ap", "tools/autopsy.py"); ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
for b in ap.bundles_only(R + "input.kicad_pcb")["list"]:
    for k, v in SETS.items():
        if (b["a"], b["b"]) == v:
            spec_nets[k] |= set(b["nets"])
bynet = collections.defaultdict(list)
for s in cache:
    bynet[s["net"]].append(s)
out = {}
for k, nets in spec_nets.items():
    cnt = collections.Counter(); mm = 0.0
    for nm in nets:
        segs = bynet.get(nm, [])
        mm += sum(math.dist(s["a"], s["b"]) for s in segs)
        code = board.GetNetInfo().GetNetItemByName(nm).GetNetCode() if hasattr(board.GetNetInfo(), "GetNetItemByName") else None
        pts = collections.Counter()
        for s in segs:
            pts[tuple(s["a"])] += 1; pts[tuple(s["b"])] += 1
        for pt, c in pts.items():
            if c > 1:
                continue
            if any(p[1] == code and math.hypot(p[2] - pt[0], p[3] - pt[1]) < 0.8 for p in pads):
                cnt["on_own_pad"] += 1; continue
            fp = [p for p in pads if p[1] != code and math.hypot(p[2] - pt[0], p[3] - pt[1]) < 0.8]
            ot = any(s2["net"] != nm and s2["layer"] == segs[0]["layer"] and min(math.dist(pt, s2["a"]), math.dist(pt, s2["b"])) < 0.8 for n2, ss in bynet.items() for s2 in ss)
            cnt["foreign_pad" if fp else ("other_trunk" if ot else "open_space_or_edge")] += 1
    out[k] = dict(cache_mm_sum_nets=round(mm, 1), nets=len(nets), dangling=dict(cnt), table=tab[k])
json.dump(out, open("runs/builder/e465/cut.json", "w"), indent=1)
for k, v in out.items():
    print(k, v["cache_mm_sum_nets"], v["dangling"])
