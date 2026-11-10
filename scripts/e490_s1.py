"""E490 s1 (offline): Table 1 = DSN header/network rule diff A vs A2 vs C; Table 2 = per-net vias A/A2/C, C's extra vias vs held bus.
uv run python scripts/e490_s1.py -> runs/builder/e490/s1.json (prints one summary)."""
import json, math, re, importlib.util, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
E = R / "runs/builder/e487"
O = R / "runs/builder/e490"
O.mkdir(parents=True, exist_ok=True)
sp = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
KK = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]


def dsn_parts(arm):
    t = (E / arm / "fr-work/board.dsn").read_text()
    i = t.index("(network")
    head = t[:i].split("\n", 1)[1]
    net = t[i:]
    rules = sorted(set(re.findall(r"\((?:rule|width|clearance|via|use_via|use_layer|circuit)[^()]*(?:\([^()]*\))?[^()]*\)", net)))
    return head, rules, len(re.findall(r"\(wire\b", t)), len(re.findall(r"\(via\b", t)), len(re.findall(r"\(type fix\)|\(type protect\)", t))


P = {a: dsn_parts(a) for a in ("A", "A2", "C")}
t1 = dict(head_same_A_C=P["A"][0] == P["C"][0], head_same_A_A2=P["A"][0] == P["A2"][0],
          rules_same_A_C=P["A"][1] == P["C"][1], wires_dsn={a: P[a][2] for a in P}, fixed_items_dsn={a: P[a][4] for a in P})
B = {}
for a in ("A", "A2", "C"):
    bb = ap.parse_board(E / a / "routed.kicad_pcb")
    nets = bb["nets"]
    B[a] = bb
    cnt = {}
    for v in bb["vias"]:
        cnt[nets[v[4]]] = cnt.get(nets[v[4]], 0) + 1
    B[a + "_v"] = cnt
RX = re.compile(r"^\s+(free|via|wires|walled)\s+(.+?)\s+([\d.]+) mm\s+at ")


def rows(a):
    t = (E / a / "autopsy.json").read_text()
    o, i = json.JSONDecoder().raw_decode(t)
    return [dict(cause=m.group(1), net=m.group(2)) for m in map(RX.match, t[i:].splitlines()) if m]


auto = {a: rows(a) for a in ("A", "A2", "C")}
opn = {a: {o["net"] for o in auto[a]} for a in auto}
freed = sorted((opn["A"] & opn["A2"]) - opn["C"])
viaopen = sorted({o["net"] for o in auto["A"] if o["cause"] == "via"})
bus = json.load(open(R / "data/trunks-e484" / "1efb10c525127ea8.json"))
bseg = [(s["a"], s["b"], s["layer"]) for s in bus["segments"]]


def dseg(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - u * dx, p[1] - ay - u * dy)


def dist(p):
    return min(dseg(p, a, b) for a, b, _ in bseg)


allnets = set(B["A_v"]) | set(B["C_v"]) | set(B["A2_v"])
tot = {a: sum(v for n, v in B[a + "_v"].items() if n not in KK) for a in ("A", "A2", "C")}
# extra vias in C: net with C count above max(A,A2); distance of C's vias on those nets
nets = B["C"]["nets"]
extra_pts = []
for n in allnets - set(KK):
    d = B["C_v"].get(n, 0) - max(B["A_v"].get(n, 0), B["A2_v"].get(n, 0))
    if d > 0:
        pts = [(v[0], v[1]) for v in B["C"]["vias"] if nets[v[4]] == n]
        extra_pts += [(n, round(dist(p), 2)) for p in pts[:d + 0]]
ds = sorted(x[1] for x in extra_pts)
near = sum(1 for d in ds if d <= 2)
# baseline: all A vias distance <=2 mm fraction
allA = [dist((v[0], v[1])) for v in B["A"]["vias"] if B["A"]["nets"][v[4]] not in KK]
fracA = sum(1 for d in allA if d <= 2) / max(1, len(allA))
busvias = sum(B["C_v"].get(k, 0) for k in KK)
t2 = dict(nonbus_vias=tot, bus_vias_C=busvias, freed_n=len(freed),
          freed_vias=dict(A=sum(B["A_v"].get(n, 0) for n in freed), A2=sum(B["A2_v"].get(n, 0) for n in freed), C=sum(B["C_v"].get(n, 0) for n in freed)),
          viaopen_nets=len(viaopen), viaopen_vias=dict(A=sum(B["A_v"].get(n, 0) for n in viaopen), C=sum(B["C_v"].get(n, 0) for n in viaopen)),
          extra_nets_C=len({x[0] for x in extra_pts}), extra_vias_C=len(extra_pts), extra_within2mm=near,
          extra_median_mm=ds[len(ds) // 2] if ds else None, frac_A_vias_within2mm=round(fracA, 3),
          extra_frac_within2mm=round(near / max(1, len(ds)), 3))
rows = {a: {k: json.load(open(E / a / "log.json")) if False else None for k in ()} for a in ()}
json.dump(dict(t1=t1, t2=t2, freed=freed), open(O / "s1.json", "w"), indent=1)
print(json.dumps(dict(t1=t1, t2=t2)))
