"""E392 (informational): trunk wires in the DSN handed to Freerouting. usage: e392_count.py <short> <dsn> <input.kicad_pcb>
-> runs/builder/e392/<short>.json. FR start 'unrouted' with vs without the trunk wires; trunk chain ends vs pads."""
import re, sys, json, subprocess, math, collections
from pathlib import Path
sys.path.insert(0, ".")
from eval.baselines import freerouting as base

short, dsn, inp = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
out = Path("runs/builder/e392").resolve(); out.mkdir(parents=True, exist_ok=True)
text = dsn.read_text()
wi = text.index("(wiring")
head, wiring = text[:wi], text[wi:]
WIRE = re.compile(r'[ \t]*\(wire\s*\(path\s+(\S+)\s+(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\)\s*\(net ("[^"]*"|\S+)\)\s*(?:\(type (\w+)\))?\s*\)\n?')
wires = list(WIRE.finditer(wiring))


def fr_start(t, tag):
    d = out / (short + "-" + tag + ".dsn"); d.write_text(t)
    lg = out / (short + "-" + tag + ".log")
    with open(lg, "w") as lf:
        try:
            subprocess.run([str(base.FREEROUTING), "-de", str(d), "-do", str(out / "x.ses"), "-mt", "1",
                            "--router.job_timeout=00:00:03", "--router.fanout.enabled=false"],
                           stdout=lf, stderr=subprocess.STDOUT, timeout=90, cwd=out)
        except subprocess.TimeoutExpired:
            pass
    m = re.search(r"for (\d+) unrouted", lg.read_text())
    return int(m.group(1)) if m else None


res = {"short": short, "trunk_wires": len(wires), "types": dict(collections.Counter(m.group(8) for m in wires))}
res["fr_start_with"] = fr_start(text, "with")
res["fr_start_without"] = fr_start(head + WIRE.sub("", wiring), "without")

# geometry: chains of segments per net by shared endpoints (um); ends of degree 1 vs pads of the net
import pcbnew
b = pcbnew.LoadBoard(inp)
pads = collections.defaultdict(list)
for p in b.GetPads():
    c = p.GetPosition(); s = p.GetSize()
    pads[p.GetNetname()].append((c.x / 1e6, c.y / 1e6, min(s.x, s.y) / 2e6, p.GetPadName(), p.GetParentFootprint().GetReference(),
                                 p.GetOrientationDegrees(), p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu), p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH))
deg = collections.Counter(); ends = {}
for i, m in enumerate(wires):
    n = m.group(7).strip('"')
    for k in (3, 5):
        key = (n, round(float(m.group(k))), round(float(m.group(k + 1))))
        deg[key] += 1; ends[key] = m.group(1)
free = [k for k, v in deg.items() if v == 1]
cls = collections.Counter(); samples = []
for (n, x, y) in free:
    X, Y = x / 1000, -y / 1000
    best = None
    for (px, py, r, nm, ref, ori, f, bk, th) in pads.get(n, []):
        d = math.hypot(px - X, py - Y)
        if best is None or d < best[0]:
            best = (d, r, ref, nm, ori, f, bk, th)
    if best is None: cls["no pad on net"] += 1
    elif best[0] < 0.005: cls["end on pad centre"] += 1
    elif best[0] <= best[1]: cls["end inside pad, off centre"] += 1
    else: cls["end free in air (bus continues via FR)"] += 1
    if best and best[0] > 0.005 and len(samples) < 6:
        samples.append([n, round(best[0], 3), best[2], best[3], best[4], best[5], best[6], best[7]])
res["chain_ends_total"] = len(deg); res["chain_ends_free"] = len(free); res["free_end_class"] = dict(cls); res["samples"] = samples
# chains: union-find over segments sharing an endpoint; a trunk connection = chain whose two free ends both sit in a pad of the net
par = list(range(len(wires)))
def f(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
first = {}
for i, m in enumerate(wires):
    n = m.group(7).strip('"')
    for k in (3, 5):
        key = (n, round(float(m.group(k))), round(float(m.group(k + 1))))
        if key in first: par[f(i)] = f(first[key])
        else: first[key] = i
def inpad(key):
    n, x, y = key; X, Y = x / 1000, -y / 1000
    return any(math.hypot(px - X, py - Y) <= max(r, 0.005) for (px, py, r, *_) in pads.get(n, []))
ch = collections.defaultdict(list)
for key in free: ch[f(first[key])].append(key)
res["chains"] = len({f(i) for i in range(len(wires))})
res["chains_pad_to_pad"] = sum(1 for ks in ch.values() if len(ks) == 2 and all(inpad(k) for k in ks))
res["chains_one_end_pad"] = sum(1 for ks in ch.values() if sum(inpad(k) for k in ks) == 1)
res["chains_no_pad_end"] = sum(1 for ks in ch.values() if not any(inpad(k) for k in ks))
res["fr_credit"] = (res["fr_start_without"] or 0) - (res["fr_start_with"] or 0)
json.dump(res, open(out / (short + ".json"), "w"))
print(json.dumps({k: v for k, v in res.items() if k.startswith(("chain", "fr_"))}))
