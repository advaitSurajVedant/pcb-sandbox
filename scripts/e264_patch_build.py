"""one-off: derive scripts/e264_build.py from e261_build.py"""
p = "scripts/e264_build.py"
s = open("scripts/e261_build.py").read()
s = s.replace('OUT = ROOT / "runs/builder/e261"', 'OUT = ROOT / "runs/builder/e264"')
s = s.replace('def write_board(d, od, plan, name):', 'def write_board(d, od, plan, name, cur, active):')
s = s.replace('board = pcbnew.LoadBoard(str(d / "input.kicad_pcb"))\n    padsl', 'board = pcbnew.LoadBoard(str(cur))\n    for p_ in board.GetPads():\n        if p_.GetNetname() not in active:\n            p_.SetNetCode(0)\n    for t_ in board.GetTracks():\n        if t_.GetNetname() not in active:\n            t_.SetNetCode(0)\n    padsl')
s = s.replace('''def main(tag):
    global KEEP
    if len(sys.argv) > 3:
        KEEP = set(json.loads(Path(sys.argv[3]).read_text()).get(tag, []))
''', '''def main(tag):
    # usage: e264_build.py <tag> <bidx> <ripped board> <out dir> <json: list of ripped net names>
    bidx = int(sys.argv[2]); cur = Path(sys.argv[3]); od = Path(sys.argv[4])
    ripped = json.loads(Path(sys.argv[5]).read_text())
''')
s = s.replace('''    gr = ap.Grid(bi, clr, w, rules["via"], rules["edge_clearance"])
    owner, rows, plan''', '''    bir = ap.parse_board(cur)
    nets_idx = {n: i for i, n in enumerate(bir["nets"])}
    gr = ap.Grid(bir, clr, w, rules["via"], rules["edge_clearance"])
    owner, rows, plan''')
s = s.replace('''        row = {"i": i, "wires": len(nets), "D": round(D, 1), "ok": False, "why": ""}
        rows.append(row)
''', '''        row = {"i": i, "wires": len(nets), "D": round(D, 1), "ok": False, "why": ""}
        rows.append(row)
        if i != bidx:
            row["why"] = "other"
            continue
''')
s = s.replace('float(sys.argv[2]) if len(sys.argv) > 2 else 1.0', '1.0')
s = s.replace('''    od = OUT / tag
    od.mkdir(parents=True, exist_ok=True)
    (od / "stubs.json").write_text(json.dumps(rows))
    write_board(d, od, plan, name)''', '''    od.mkdir(parents=True, exist_ok=True)
    (od / "stubs.json").write_text(json.dumps(rows))
    if plan:
        bn = set(plan[0]["nets"])
        write_board(d, od, plan, name, cur, bn | set(ripped))''')
s = s.replace('"D_ok": round(cov, 1), "why": why,', '"D_ok": round(cov, 1), "why": rows[bidx]["why"], "ok1": bool(plan),')
s = s.replace("E261", "E264")
open(p, "w").write(s)
