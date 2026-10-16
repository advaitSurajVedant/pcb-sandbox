"""Register joint-search v4 (pcb-9tv1): candidate json, pending line, table.md. One-off."""
import json
from pathlib import Path

p = Path("router/candidates/joint-search.json")
d = json.loads(p.read_text())
d["command_v3"] = d["command"]
d["command"] = [a for a in d["command"] if a != "--copper-contact"] + ["--v4"]
d["version"] = 4
d["note"] = ("v4 (pcb-9tv1): v2's command plus --v4 (no --copper-contact): the search's value is (shorts, designer-required "
             "joins open, counted errors) of the legal copper, so a state that e9 counts open is not 'complete'; variants "
             "after state 0 in the order spread3, spread0, icm4 (pair: state 0 and spread3 routed together), stop at the "
             "first complete; the input's .kicad_dru/.kicad_pro go with every trial (P0 needs them). Builder "
             "informational: 6 targets x 2 runs + 5 controls x 2, table runs/builder/joint-search-v4/table.md. "
             "command_v3 kept. " + d["note"])
d["deterministic"] = "as v2 plus: the pick depends on routers finishing inside 275 s (under load 12 routes at once spread0/icm4 had no time)"
p.write_text(json.dumps(d, indent=1) + "\n")

pend = Path("registry/pending.txt")
t = pend.read_text()
if "joint-search@v4" not in t:
    pend.write_text(t + ("" if t.endswith("\n") else "\n") + "joint-search@v4\n")

rows = []
for run in ("r1", "r2"):
    for ln in Path(f"runs/builder/js4s2/{run}/rows.jsonl").read_text().splitlines():
        r = json.loads(ln)
        rows.append((r["board"], run, r))
out = ["# joint-search-v4 fast loop (builder, informational; one route each, e9 clean rule)", "",
       "board | run | v4_clean | same bytes as v4 | open | clean | placer+search s | final route s", "-|-|-|-|-|-|-|-"]
for b, run, r in sorted(rows):
    out.append(f"{b} | {run} | {r['v4_clean']} | {r['same_as_v4']} | {r['open']} | {r['clean']} | {r['placer_s']} | {r['route_s']}")
Path("runs/builder/joint-search-v4").mkdir(parents=True, exist_ok=True)
Path("runs/builder/joint-search-v4/table_step2.md").write_text("\n".join(out) + "\n")

card = {"run_id": "2026-10-16-builder-js4", "role": "builder", "task": "pcb-9tv1",
        "hypothesis": "the search's 'complete' test used the old value, so it stopped on boards e9 counts open; with a value over the required joins and variants spread3/spread0/icm4 it finds clean placements on near boards",
        "commit": "HEAD",
        "config": {"candidate": "joint-search@v4", "command": "router/candidates/joint-search.json", "switches": ["--v4"]},
        "dataset": "place-v2-rs: 6 near boards x 2 runs, 5 clean-in-placement-v4 controls x 2 runs",
        "seeds": [0], "budget": {"wall_s": 300, "gpu_h": 0}, "used": {"wall_s": 5000, "gpu_h": 0},
        "outputs": ["runs/builder/joint-search-v4/table_step2.md"],
        "informational_metrics": {"targets_clean_both_runs": "3 of 6 (bee-light, fan_controller, ThinkerShield)",
                                  "iCE40-IO": "clean run 1, open 2 run 2 (12 routers at once: no time for spread0)",
                                  "controls": "5 of 5 clean, v4 bytes kept, both runs"},
        "status": "done"}
Path("registry/runs/2026-10-16-builder-js4.json").write_text(json.dumps(card, indent=1) + "\n")
