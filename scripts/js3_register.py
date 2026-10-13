"""Register joint-search-v3 (pcb-omt0): v2's command + --copper-contact; run card. Informational numbers only."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
p = R / "router/candidates/joint-search.json"
d = json.loads(p.read_text())
assert d["version"] == 2 and "--copper-contact" not in d["command"]
d["command_v2"] = list(d["command"])
d["command"] = d["command"] + ["--copper-contact"]
d["version"] = 3
d["deterministic"] = "v3 as v2 (the placer with the switch is deterministic; pick depends on routers finishing inside 275 s). " + d["deterministic"]
d["note"] = ("v3 (pcb-omt0): v2's command plus --copper-contact (default off in router/search/place_search.py): the switch "
             "of placement-v6 goes onto the placer command of EVERY state (state 0, icm4, spread0, spread3); nothing "
             "else changes (trials, order, 275 s stop, pick rule); command_v2 kept. Builder informational. T1 placement "
             "table, no routing, 69 boards x 4 states, placer at the search's settings with and without the switch: "
             "P0 ok on every switched board (276 of 276), no placer failure; CHANGED-BOARDS place-v2 = 4 "
             "(NavigationThing_NavigationThing: all 4 states; VariableGainAmplifier_AnalogFrontEnd: spread3; "
             "avr_frs_shield_avr_frs: icm4, spread3; clock_cb2: v4-spread2, spread0), place-v1 = none. T2 routed control "
             "(search by command, budget 300 s, then eval.e2e): NavigationThing returned icm4, P0 ok, T0 true, T1 0 "
             "(v2: 1 in 3 of 3), T2 .9889 (v2 .9556), T3 0 (v2 6); VariableGainAmplifier icm4, T1 0, T2 .9550 (v2 "
             ".9550/.9459/.9369; load1 12.5, LOADED); avr_frs_shield state 0, T2 1.0, clean (as v2); clock_cb2 state 0, "
             "T1 0, T2 1.0 clean (v2 .9912, T3 15). Word REGISTERED. One run per board: not a score. Not measured: "
             "any board outside the 4 changed ones is not routed (their placements are byte-identical in every state, "
             "so the search's choices there equal v2's, apart from timing); no hidden test; no Referee result. "
             "Tables: runs/builder/joint-search-v3-reg/. ") + d["note"]
p.write_text(json.dumps(d, indent=1) + "\n")
card = {
    "run_id": "2026-10-13-builder-pcb-omt0-01", "role": "builder", "task": "pcb-omt0",
    "hypothesis": ("joint-search with --copper-contact on every state's placer command returns a placement for "
                   "NavigationThing_NavigationThing with T1 0, and no routed changed board gets P0, T0 or T1 worse than "
                   "joint-search-v2's stored rows"),
    "commit": "uncommitted (driver commits the step); base ca8f29a",
    "config": {"commands": ["python3 scripts/js3_t1.py runs/builder/joint-search-v3-reg",
                            "python3 scripts/js3_t2.py NavigationThing_NavigationThing "
                            "VariableGainAmplifier_AnalogFrontEnd avr_frs_shield_avr_frs clock_cb2",
                            "python3 scripts/js3_register.py", "tools/q uv run python -m pytest -q tests/test_place_search.py"],
               "pinning": "os.sched_setaffinity CPUs 8-15,24-31, 4 placer runs at a time, T2 one board at a time"},
    "dataset": "place-v2 (35) and place-v1 (34) stored placement-v4 inputs under runs/eval",
    "seeds": [0], "budget": {"wall_s": 3600, "gpu_h": 0}, "used": {"wall_s": 2400, "gpu_h": 0},
    "outputs": ["runs/builder/joint-search-v3-reg/t1.tsv", "runs/builder/joint-search-v3-reg/t2/t2.jsonl",
                "runs/builder/joint-search-v3-reg/summary.json", "router/candidates/joint-search.json",
                "router/search/place_search.py", "tests/test_place_search.py"],
    "informational_metrics": {"T1_changed_place_v2": 4, "T1_changed_place_v1": 0, "P0_switched": "276 of 276",
                              "navigationthing_T1": [1, 0], "navigationthing_T2": [0.9556, 0.9889],
                              "routed_boards": 4, "word": "REGISTERED"},
    "status": "done",
}
(R / "registry/runs/2026-10-13-builder-pcb-omt0-01.json").write_text(json.dumps(card))
summ = {"word": "REGISTERED", "changed": json.loads((R / "runs/builder/joint-search-v3-reg/summary_t1.json").read_text())["changed"],
        "t2": [json.loads(x) for x in (R / "runs/builder/joint-search-v3-reg/t2/t2.jsonl").read_text().splitlines()]}
(R / "runs/builder/joint-search-v3-reg/summary.json").write_text(json.dumps(summ, indent=1))
print("registered v3")
