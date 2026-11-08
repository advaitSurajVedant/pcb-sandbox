import json, re, os, importlib.util, collections, math
W = "runs/builder/e453/c1/work/plain-karabas-nano_karabas-nano-revB"
F = W + "/fr-work/"
D = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
inp = open(W + "/input.kicad_pcb").read()
nets = {n: int(i) for i, n in re.findall(r'\(net (\d+) "([^"]*)"\)', inp)}
os.makedirs("runs/builder/e457", exist_ok=True)


def nm(s):
    return s.strip().strip('"')


def flip(pts):
    return [v if i % 2 == 0 else -v for i, v in enumerate(pts)]


def from_cache():
    d = json.load(open("data/trunks-v62/c82febb9497cd46e.json"))
    return [(e["net"], e["layer"], e["w"], [e["a"][0], e["a"][1], e["b"][0], e["b"][1]]) for e in d["segments"]], 0


def from_dsn(p):
    t = open(p).read()
    t = t[t.index("(wiring"):]
    ws = []
    for m in re.finditer(r'\(wire \(path (\S+) (\S+)\s+([-\d.\s]+)\)\s*\(net ("[^"]*"|[^\s)]+)\)', t):
        pts = flip([float(x) / 1000 for x in m.group(3).split()])
        ws.append((nm(m.group(4)), m.group(1), float(m.group(2)) / 1000, pts))
    return ws, len(re.findall(r'\(via ', t))


def from_ses(p):
    t = open(p).read()
    t = t[t.index("(network_out"):]
    ws = []
    nv = 0
    for blk in re.split(r'\n\s+\(net ', t)[1:]:
        net = nm(blk.split("\n")[0])
        for m in re.finditer(r'\(path (\S+) (\S+)\s+([-\d.\s]+)\)', blk):
            pts = flip([float(x) / 10000 for x in m.group(3).split()])
            ws.append((net, m.group(1), float(m.group(2)) / 10000, pts))
        nv += len(re.findall(r'\(via ', blk))
    return ws, nv


def score(name, ws):
    add = []
    cnt = collections.Counter()
    ln = collections.Counter()
    for net, lay, wd, pts in ws:
        if net not in nets:
            continue
        cnt[net] += 1
        for i in range(0, len(pts) - 3, 2):
            ln[net] += math.dist(pts[i:i + 2], pts[i + 2:i + 4])
            add.append('(segment (start %.4f %.4f) (end %.4f %.4f) (width %.3f) (layer "%s") (net %d))' % (pts[i], pts[i + 1], pts[i + 2], pts[i + 3], wd, lay, nets[net]))
    p = "runs/builder/e457/%s.kicad_pcb" % name
    open(p, "w").write(inp.rstrip().rstrip(")") + "\n" + "\n".join(add) + "\n)\n")
    r = A.bundles_only(W + "/input.kicad_pcb", p, D)
    t = {"_total": r.get("ours_mm"), "_designer": r.get("designer_mm")}
    for b in r["list"]:
        t[b["a"] + "->" + b["b"]] = b.get("ours_mm")
        t["d:" + b["a"] + "->" + b["b"]] = b.get("designer_mm")
    t["_wires"] = {n: [cnt[n], round(ln[n], 1)] for n in ("/SPECIAL", "/MAGIC", "/TURBO")}
    return t


out = {}
for name, fn, arg in (("i_cache", from_cache, None), ("ii_iii_pass1_in", from_dsn, F + "board.dsn"), ("iv_pass1_out", from_ses, F + "board.ses"), ("v_p2_in", from_dsn, F + "p2-0.dsn")):
    ws, nv = fn(arg) if arg else fn()
    out[name] = score(name, ws)
    out[name]["_nvia"] = nv
    out[name]["_nwire"] = len(ws)
json.dump(out, open("runs/builder/e457/table.json", "w"), indent=1)
ks = ["J5->U6", "J6->U2", "U1->U2", "J5->RN5", "RN5->U6", "_total", "_nwire", "_nvia", "_wires"]
for s, t in out.items():
    print(s, {k: t.get(k) for k in ks})
print("designer", {k: v for k, v in out["v_p2_in"].items() if k.startswith("d:") or k == "_designer"})
