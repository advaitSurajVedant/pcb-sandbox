from pathlib import Path

p = Path("router/e597_loop_launch.py")
s = p.read_text()
a = s.index("def rank_board(board):")
b = s.index("def make_rank(out):")
s = s[:a] + '''def rank_board(board):
    """[(id, 0.0)] in generator order (spot id ascending): a pipeline has no designer board to rank by."""
    ids = sorted(json.load(open(GATE))[board]["ok_ids"])
    return [(i, 0.0) for i in ids]


''' + s[b:]
s = s.replace('{"id": i, "arm": "C%03d" % i, "dist_mm": dm}', '{"id": i, "arm": "C%03d" % i}')
old = s[s.index('        fdir = out / "arms"'):s.index('        sel = {}')]
new = '''        rdir = ROOT / "runs/e595-repair/out" / board   # record's picked layout (unrepaired), byte copy
        if not (rdir / "placed.kicad_pcb").is_file():
            print("RECORD layout missing", board)
            continue
        fdir = out / "arms" / board / "OWN-state0"
        if not (fdir / "placed.kicad_pcb").is_file():
            info = L.build_layout(board, "OWN", "state0", {})
            if not info.get("p0"):
                print("OWN layout failed P0", board)
                continue
        spots = rk[board][:a.max_spots] if a.max_spots else rk[board]
        for run in range(a.free_runs):
            go(board, "RECORD", run, rdir, "free")
        for run in range(a.free_runs):
            go(board, "OWN", run, fdir, "own")
'''
s = s.replace(old, new)
s = s.replace("designer's big-part poses first; FlashProgrammer keeps 12 spread over that ranking.", "spot id ascending (no designer data); FlashProgrammer keeps 12 spread over it.")
p.write_text(s)
