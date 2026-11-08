import json, re, os, importlib.util
R = "runs/builder/e453/c1/work"
D = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
E454 = json.load(open("runs/builder/e454/table.json"))
os.makedirs("runs/builder/e455", exist_ok=True)
out = {}
for arm in ("plain", "e453"):
    w = R + "/" + arm + "-karabas-nano_karabas-nano-revB"
    inp = open(w + "/input.kicad_pcb").read()
    nets = {n: int(i) for i, n in re.findall(r'\(net (\d+) "([^"]*)"\)', inp)}
    dsn = open(w + "/fr-work/p2-0.dsn").read()
    dsn = dsn[dsn.index("(wiring"):]
    add = []; nw = nv = 0
    for m in re.finditer(r'\(wire \(path (\S+) (\S+)\s+([-\d.\s]+)\)\(net ("[^"]*"|[^\s)]+)\)\(type protect\)', dsn):
        lay, wd, pts, net = m.group(1), float(m.group(2)) / 1000, [float(x) / 1000 for x in m.group(3).split()], m.group(4).strip('"')
        if net not in nets:
            continue
        for i in range(0, len(pts) - 3, 2):
            add.append('(segment (start %.4f %.4f) (end %.4f %.4f) (width %.3f) (layer "%s") (net %d))' % (pts[i], -pts[i+1], pts[i+2], -pts[i+3], wd, lay, nets[net]))
            nw += 1
    for m in re.finditer(r'\(via "[^"]*"\s+(\S+) (\S+) \(net ("[^"]*"|[^\s)]+)\)\(type protect\)', dsn):
        net = m.group(3).strip('"')
        if net in nets:
            add.append('(via (at %.4f %.4f) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") (net %d))' % (float(m.group(1)) / 1000, -float(m.group(2)) / 1000, nets[net]))
            nv += 1
    p = "runs/builder/e455/plan-%s.kicad_pcb" % arm
    open(p, "w").write(inp.rstrip().rstrip(")") + "\n" + "\n".join(add) + "\n)\n")
    r = A.bundles_only(w + "/input.kicad_pcb", p, D)
    snap = [x for x in E454[arm] if x.startswith("01")]
    laid = E454[arm][snap[0]] if snap else {}
    t = {"_wires": nw, "_vias": nv, "_total_plan_mm": r.get("ours_mm"), "_total_laid_mm": (laid.get("_total") or [None])[0]}
    for b in r["list"]:
        k = b["a"] + "->" + b["b"]
        t[k] = {"plan_mm": b.get("ours_mm"), "designer_mm": b.get("designer_mm"), "laid_mm": (laid.get(k) or [None])[0]}
    out[arm] = t
json.dump(out, open("runs/builder/e455/table.json", "w"), indent=1)
for arm, t in out.items():
    print(arm, t["_wires"], t["_vias"], t["_total_plan_mm"], t["_total_laid_mm"])
    for k in ("J5->U6", "J6->U2", "U1->U2", "J5->RN5", "RN5->U6"):
        print("  ", k, t.get(k))
