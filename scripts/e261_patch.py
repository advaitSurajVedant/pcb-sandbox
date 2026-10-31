"""one-off: patch e261_build.py (adds the board writer)."""
from pathlib import Path
f = Path(__file__).parent / "e261_build.py"
s = f.read_text()
i = s.index('"pad_nets": {n: [[ap_[0]')
j = s.index('\n', i)
s = s[:i] + '"pad_pos": {n: [list(ends[n][0]), list(ends[n][1])] for n in nets}})' + s[j:]
s = s.replace('''    (od / "stubs.json").write_text(json.dumps(rows))''', '''    (od / "stubs.json").write_text(json.dumps(rows))
    write_board(d, od, plan, name)''')
s = s.replace("    owner, rows = {}, []", "    owner, rows, plan = {}, [], []")
W = '''def write_board(d, od, plan, name):
    import pcbnew
    MM = pcbnew.FromMM
    board = pcbnew.LoadBoard(str(d / "input.kicad_pcb"))
    padsl = list(board.GetPads())
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("E261")
    fp.SetFPID(pcbnew.LIB_ID("E261", "standin"))
    board.Add(fp)
    for P in plan:
        pn_ = {}
        for n, poss in P["pad_pos"].items():
            lst = []
            for pos in poss:
                cand = [p for p in padsl if p.GetNetname() == n]
                b = min(cand, key=lambda p: math.hypot(pcbnew.ToMM(p.GetPosition().x) - pos[0], pcbnew.ToMM(p.GetPosition().y) - pos[1]))
                lst.append([b.GetParentFootprint().GetReference(), b.GetNumber()])
                b.SetNetCode(0)
            pn_[n] = lst
        P["pad_nets"] = pn_
        net = pcbnew.NETINFO_ITEM(board, P["S"])
        board.Add(net)
        for end, pos, L in (("a", P["Pa"], P["LA"]), ("b", P["Pb"], P["LB"])):
            pad = pcbnew.PAD(fp)
            pad.SetShape(pcbnew.PAD_SHAPE_RECT)
            pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
            pad.SetSize(pcbnew.VECTOR2I(MM(P["W"]), MM(P["W"])))
            ls = pcbnew.LSET()
            ls.AddLayer(L)
            pad.SetLayerSet(ls)
            pad.SetPosition(pcbnew.VECTOR2I(MM(pos[0]), MM(pos[1])))
            pad.SetNumber(P["S"] + end)
            pad.SetNet(net)
            fp.Add(pad)
        for n, a, b, L in P["stubs"]:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1])))
            t.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1])))
            t.SetWidth(MM(P["w"]))
            t.SetLayer(L)
            t.SetNetCode(0)
            t.SetLocked(True)
            board.Add(t)
    pcbnew.SaveBoard(str(od / "input.kicad_pcb"), board)
    pro = json.loads((d / "input.kicad_pro").read_text())
    ns = pro["net_settings"]
    base = dict(ns["classes"][0])
    for P in plan:
        c = dict(base)
        c.update(name="E261_%d" % P["i"], track_width=round(P["W"], 4), priority=0)
        ns["classes"].append(c)
        ns.setdefault("netclass_patterns", []).append({"netclass": c["name"], "pattern": P["S"]})
    (od / "input.kicad_pro").write_text(json.dumps(pro, indent=2))
    (od / "plan.json").write_text(json.dumps({"board": name, "plan": plan, "skipped": []}))


def main(tag):'''
s = s.replace("def main(tag):", W, 1)
s = s.replace('"D_ok": round(cov, 1), "why": why}', '"D_ok": round(cov, 1), "why": why, "order": {o: sum(1 for r in rows if r.get("order") == o and r["ok"]) for o in ("same", "mirrored", "twist")}}')
f.write_text(s)
