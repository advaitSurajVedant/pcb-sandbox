from pathlib import Path
p = Path("scripts/e411_section.py"); s = p.read_text()
def rep(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b, 1)
rep('"""E410 s1:', '"""E411 s1 (copy of e410_section.py + neighbour lift):')
rep('exec(head, g)\n', 'exec(head, g)\nS = g["S"]\n')
rep('OUT = ROOT / "runs/builder/e410"', 'OUT = ROOT / "runs/builder/e411"')
rep('mm = pcbnew.ToMM\n', '''mm = pcbnew.ToMM
BOX = g["BOX"]
s2 = json.load(open(ROOT / "runs/builder/e409/s2.json"))
hits = set()
for _r in s2:
    if _r["sq"] == wi:
        hits |= set(_r["hits"])
lifted_nets = set(json.load(open(ROOT / "runs/builder/e410/w%d.json" % wi))["todo"])
NB = sorted(hits - lifted_nets)


def cut_nets(routed, dst, win, only):
    bd = pcbnew.LoadBoard(str(routed)); mmf = pcbnew.FromMM; tmm = pcbnew.ToMM
    n = {"tracks": 0, "vias": 0}
    for t in list(bd.GetTracks()):
        if t.GetNetname() not in only:
            continue
        cls = t.GetClass()
        if cls == "PCB_VIA":
            q = t.GetPosition()
            if R3.inside(tmm(q.x), tmm(q.y), win):
                bd.RemoveNative(t); n["vias"] += 1
        elif cls == "PCB_ARC":
            if any(R3.inside(tmm(q.x), tmm(q.y), win) for q in (t.GetStart(), t.GetMid(), t.GetEnd())):
                bd.RemoveNative(t); n["tracks"] += 1
        else:
            s_, e_ = t.GetStart(), t.GetEnd()
            x0, y0, x1, y1 = tmm(s_.x), tmm(s_.y), tmm(e_.x), tmm(e_.y)
            c = S.clip((x0, y0, x1, y1, 0, 0), *win)
            if c is None:
                continue
            dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
            net, lay, wd = t.GetNet(), t.GetLayer(), t.GetWidth()
            pieces = []
            if L2 >= 1e-12:
                ta = ((c[0] - x0) * dx + (c[1] - y0) * dy) / L2; tb = ((c[2] - x0) * dx + (c[3] - y0) * dy) / L2
                if ta > 1e-4: pieces.append((x0, y0, x0 + dx * ta, y0 + dy * ta))
                if tb < 1 - 1e-4: pieces.append((x0 + dx * tb, y0 + dy * tb, x1, y1))
            bd.RemoveNative(t); n["tracks"] += 1
            for pc in pieces:
                q = pcbnew.PCB_TRACK(bd)
                q.SetStart(pcbnew.VECTOR2I(mmf(pc[0]), mmf(pc[1]))); q.SetEnd(pcbnew.VECTOR2I(mmf(pc[2]), mmf(pc[3])))
                q.SetLayer(lay); q.SetWidth(wd); q.SetNet(net); bd.Add(q)
    pcbnew.SaveBoard(str(dst), bd); F._sidecars(routed, dst)
    return n


START = OUT / ("lifted2_w%d.kicad_pcb" % wi)
NCUT = cut_nets(lifted, START, BOX, set(NB))
print("neighbours", NB, NCUT, flush=True)
A = MF.Finisher(str(START), str(inp)).A
''')
rep("lb = pcbnew.LoadBoard(str(lifted))", "lb = pcbnew.LoadBoard(str(START))")
rep('orders = {"e409"', 'NBS = set(NB)\norders = {"e409"')
rep('"shortest": sorted(todo0, key=lambda o: o["length"])}', '"shortest": sorted(todo0, key=lambda o: o["length"]),\n          "nbfirst": sorted(todo0, key=lambda o: (o["net"] not in NBS, -o["length"]))}')
rep('"H2H": H2H,', '"nb": NB, "nb_cut": NCUT, "todo_n": len(todo0), "base_open": sum(bopen.values()),\n       "nb_lost": [r["net"] for r in best[3] if not r["kept"] and r["net"] in NBS], "H2H": H2H,')
p.write_text(s)
