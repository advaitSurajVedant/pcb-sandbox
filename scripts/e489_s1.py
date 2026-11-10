"""E489 s1, offline. Freed/lost connections of the held designer bus, Aleste (e487) vs karabas (e488); E314 recount on v65.
Writes runs/builder/e489/s1.json."""
import importlib.util, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("a", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sp.loader.exec_module(A)
OUT = ROOT / "runs/builder/e489"
OUT.mkdir(parents=True, exist_ok=True)
BOARDS = {
    "aleste": (ROOT / "runs/builder/e487", ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]),
    "karabas": (ROOT / "runs/builder/e488/karabas", ["/KB4", "/KB5", "/KB6", "/KB7", "/D3", "/D4", "/D5", "/D6", "/SPECIAL", "/MAGIC", "/TURBO"]),
}
RX = re.compile(r"^\s+(free|via|wires|walled)\s+(.+?)\s+([\d.]+) mm\s+at \[([-\d.]+), ([-\d.]+)\](?:\s+crossed by (.*))?$")


def rows(path):
    t = path.read_text()
    o, i = json.JSONDecoder().raw_decode(t)
    out = []
    for l in t[i:].splitlines():
        m = RX.match(l)
        if m:
            out.append(dict(net=m.group(2), cls=m.group(1), length=float(m.group(3)), at=[float(m.group(4)), float(m.group(5))],
                            by=[x.strip() for x in (m.group(6) or "").split(",") if x.strip()]))
    return o, out


def pseg(px, py, s):
    x1, y1, x2, y2 = s[:4]
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


def dist_line(p, q, segs, n=12):
    """min distance from the straight line p-q (sampled) to the bus copper"""
    best = 1e9
    for k in range(n + 1):
        x = p[0] + (q[0] - p[0]) * k / n
        y = p[1] + (q[1] - p[1]) * k / n
        for s in segs:
            best = min(best, pseg(x, y, s))
    return best


res = {}
for name, (base, KK) in BOARDS.items():
    arms = {}
    for arm in ("A", "A2", "C"):
        arms[arm] = rows(base / arm / "autopsy.json")
    bb = A.parse_board(base / "C" / "routed.kicad_pcb")
    nets = bb["nets"]
    bus = [t[:4] for t in bb["tracks"] if nets[t[6]] in KK]
    pads = defaultdict(list)
    for p in bb["pads"]:
        if isinstance(p[7], int) and 0 <= p[7] < len(nets):
            pads[nets[p[7]]].append((p[0], p[1]))

    def other_end(r):
        c = [(abs(math.hypot(px - r["at"][0], py - r["at"][1]) - r["length"]), (px, py)) for px, py in pads[r["net"]]]
        return min(c)[1] if c else r["at"]

    def info(r):
        q = other_end(r)
        r = dict(r, other=list(q), d_line=round(dist_line(r["at"], q, bus), 1), d_at=round(min(pseg(*r["at"], s) for s in bus), 1),
                 bus_blk=[b for b in r["by"] if b in KK])
        return r

    cnt = {a: Counter(r["net"] for r in arms[a][1]) for a in arms}
    freed, lost = [], []
    for n in set(cnt["A"]) | set(cnt["A2"]) | set(cnt["C"]):
        a, a2, c = cnt["A"][n], cnt["A2"][n], cnt["C"][n]
        if min(a, a2) > c:
            freed += [dict(info(r), n_plain=(a, a2), n_C=c) for r in [x for x in arms["A"][1] if x["net"] == n][: min(a, a2) - c]]
        if c > max(a, a2):
            lost += [dict(info(r), n_plain=(a, a2), n_C=c) for r in [x for x in arms["C"][1] if x["net"] == n][: c - max(a, a2)]]
    noise = sum(abs(cnt["A"][n] - cnt["A2"][n]) for n in set(cnt["A"]) | set(cnt["A2"]))
    plain = [info(r) for r in arms["A"][1]]
    near = sum(1 for r in plain if r["d_line"] <= 2)
    near_at = sum(1 for r in plain if r["d_at"] <= 2)
    near_c = sum(1 for r in (info(r) for r in arms["C"][1]) if r["d_line"] <= 2)
    res[name] = dict(opens={a: arms[a][0]["opens"] for a in arms}, classes={a: arms[a][0]["classes"] for a in arms},
                     freed=freed, lost=lost, noise_net_diff=noise, plainA_near2_line=near, plainA_near2_at=near_at,
                     plainA_total=len(plain), C_near2_line=near_c, C_total=len(arms["C"][1]), bus_segs=len(bus))

# table 2: newest autopsy, opens inside designer bundles vs not, by cause
D = ROOT / "runs/autopsy/fr-keepout@v65-e14-c3/dev-v2-rs2"
t2 = {}
for f in sorted(D.glob("pcbench__*.json")):
    j = json.loads(f.read_text())
    try:
        bun = A.bundles_only(ROOT / j["input"])
    except Exception as e:
        t2[j["board"]] = dict(err=str(e)[:80])
        continue
    inb = set(n for b in bun["list"] for n in b["nets"])
    c = dict(inb=Counter(), out=Counter())
    for r in j["list"]:
        c["inb" if r["net"] in inb else "out"][r["class"]] += 1
    t2[j["board"]] = dict(opens=j["opens"], inside=dict(c["inb"]), outside=dict(c["out"]), bundles=bun["bundles"], bundle_wires=bun["wires"])
res["table2"] = t2
(OUT / "s1.json").write_text(json.dumps(res, indent=1, default=str))
for n in ("aleste", "karabas"):
    r = res[n]
    print(n, r["opens"], "freed", len(r["freed"]), "lost", len(r["lost"]), "noise", r["noise_net_diff"], "plainA near", r["plainA_near2_line"], "/", r["plainA_total"], "C near", r["C_near2_line"], "/", r["C_total"])
print(json.dumps(t2)[:600])
