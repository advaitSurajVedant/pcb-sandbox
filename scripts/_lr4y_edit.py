p="scripts/board_levels.py"
s=open(p).read()
s=s.replace('''        "joint-search-v2 (run 1, one run, no verdict)": [("place", "runs/eval/joint-search-v2-place-v2-e7-r1/place-v2/")],''','''        "joint-search-v2 (3 runs, line_gain yes vs grid)": [("place", f"runs/eval/joint-search-v2-place-v2-e7-r{i}/place-v2/") for i in (1, 2, 3)],''')
s=s.replace('''    "runs/eval/placement-v4-place-v2-e7-r3/place-v2/": "scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run3.json",
''','''    "runs/eval/placement-v4-place-v2-e7-r3/place-v2/": "scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run3.json",
    "runs/eval/joint-search-v2-place-v2-e7-r1/place-v2/": "scoreboard/reports/2026-10-12-joint-search-v2-place-v2-e7-run1.json",
    "runs/eval/joint-search-v2-place-v2-e7-r2/place-v2/": "scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run2.json",
    "runs/eval/joint-search-v2-place-v2-e7-r3/place-v2/": "scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run3.json",
''',1)
open(p,"w").write(s)
v="scripts/_bl_verify.py"
t=open(v).read().replace('"joint-search-v2 (run 1"','"joint-search-v2 (3 runs"').replace("joint-search-v2-place-v2-e7-r1/place-v2/rows.jsonl","joint-search-v2-place-v2-e7-r3/place-v2/rows.jsonl")
open(v,"w").write(t)
