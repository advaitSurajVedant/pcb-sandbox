"""pcb-2cs8: make scripts/grid_x_board.py from scripts/fb_deleted_board.py (the same replay, grid copy swapped in)."""
from pathlib import Path

s = Path("scripts/fb_deleted_board.py").read_text()


def rep(old, new):
    global s
    assert old in s, old
    s = s.replace(old, new, 1)


rep('"""pcb-koml [measure] (informational): one board.',
    '"""pcb-2cs8 [measure] (informational), a copy of fb_deleted_board.py: the grid is scripts/gridroute_x.py with the\n'
    'parts of env GRIDX (comma list of ARC, HOLE, MASK; empty = stock). Rows: runs/builder/grid-x/rows/<suite>__<board>__<tag>.json.\n'
    'usage: grid_x_board.py <suite> <board> <dir> <reps> <tag>   (GRIDX in the environment)\n'
    'Original text: pcb-koml [measure] (informational): one board.')
rep('OUT = ROOT / "runs/builder/fb-deleted"', 'OUT = ROOT / "runs/builder/grid-x"')
rep('    log = src / ("candidate.log" if (src / "candidate.log").exists() else "router.log")\n',
    '    log = src / ("candidate.log" if (src / "candidate.log").exists() else "router.log" if (src / "router.log").exists() else "stdout.txt")\n'
    '    tag = sys.argv[5] if len(sys.argv) > 5 else (os.environ.get("GRIDX") or "stock").replace(",", "+")\n')
rep('"suite": suite, "board": board, "dir": d,', '"suite": suite, "board": board, "dir": d, "gridx": os.environ.get("GRIDX", ""), "tag": tag,')
rep('scratch = OUT / "work" / f"{suite}__{board}"', 'scratch = OUT / "work" / f"{suite}__{board}__{tag}"')
rep('fallback.GRIDROUTE = ROOT / "router/fr_keepout/gridroute.py"', 'fallback.GRIDROUTE = ROOT / "scripts/gridroute_x.py"')
s = s.replace('OUT / "rows" / f"{suite}__{board}.json"', 'OUT / "rows" / f"{suite}__{board}__{tag}.json"')
rep('            if k == 0:\n                shutil.copyfile(rounds[0]["board"], OUT / f"{suite}__{board}.round1.kicad_pcb")\n'
    '                (OUT / f"{suite}__{board}.round1.report.json").write_text(json.dumps(rounds[0]["report"]))\n', "")
rep('    row = {', '    OUT.mkdir(exist_ok=True)\n    row = {')
Path("scripts/grid_x_board.py").write_text(s)
