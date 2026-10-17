import json
p = "router/candidates/joint-search.json"
d = json.load(open(p))
v4 = list(d["command"])
d["command_v4"] = v4
d["command"] = v4 + ["--wide"]
d["version"] = 5
d["note"] = ("v5 (pcb-k29a): v4's command plus --wide (every placement variant is placed now and routed at the same time as state 0; "
             "up to 16 routers at once). Builder informational: fast loop 6 boards x 2 routes (jobs js5-fast-r1-20261016-100648, "
             "js5-fast-r2-20261016-102140), iCE40-IO clean in both (js-v4 run 1 not), 3 controls clean in both, "
             "table runs/builder/joint-search-v5/table.md. command_v4 kept. ") + d["note"]
json.dump(d, open(p, "w"), indent=1)
open("registry/pending.txt", "a").write("joint-search@v5\n")
card = {
    "run_id": "2026-10-16-builder-js5", "role": "builder", "task": "pcb-k29a",
    "hypothesis": "routing all placement variants at once with state 0 (--wide) lets boards that run out of time in js-v4's one-at-a-time order finish clean",
    "commit": "HEAD",
    "config": {"candidate": "joint-search@v5", "command": "router/candidates/joint-search.json", "switches": ["--v4", "--wide"]},
    "dataset": "6 boards (3 targets, 3 controls), place-v2 budget", "seeds": [0],
    "budget": {"wall_s": 600, "gpu_h": 0}, "used": {"wall_s": 0, "gpu_h": 0},
    "outputs": ["runs/builder/joint-search-v5/table.md", "runs/builder/joint-search-v5/cluster.md"],
    "informational_metrics": {"jobs": "js5-fast-r1-20261016-100648, js5-fast-r2-20261016-102140",
                              "most routers at once": 12, "targets_clean_both_routes": "iCE40-IO",
                              "controls_clean_both_routes": "3 of 3", "decision": "PASS"},
    "status": "done"}
json.dump(card, open("registry/runs/2026-10-16-builder-js5.json", "w"), indent=1)
