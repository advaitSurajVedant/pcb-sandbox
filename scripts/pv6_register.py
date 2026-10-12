import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
p = R / "router/candidates/placement.json"
d = json.loads(p.read_text())
assert d["version"] == 5 and d["command"][-1] == "--copper-edge"
d["command"] = d["command"][:-1] + ["--copper-contact"]  # v4's command + the one new switch (not v5's)
d["version"] = 6
d["note"] = ("v6 (pcb-3cxy): v4's command plus --copper-contact (NOT v5's --copper-edge): a repair pass after v4's "
             "placement moves only the free parts whose pad copper touches netless copper-layer items (the board's text "
             "and graphics, other parts' footprint segments) or whose own netless items touch another part's pad; each "
             "goes to its best cell that keeps clear (cell-conservative), else stays as v4 and is counted "
             "(contact_fallback). Boards without such contact are byte-identical to v4. Builder informational, placer + "
             "p1 P0 check + KiCad DRC, 2 routes of each changed place-v2 board (fr-keepout v21, 300 s, seed 0): P0 35/35 "
             "(place-v2) and 34/34 (place-v1); 2 of 35 place-v2 placements differ (clock_cb2, NavigationThing), 0 of 34 "
             "place-v1; clock_cb2 shorting_items 5 -> 0, NavigationThing clearance 3 -> 0 before routing; routed T1 0 and "
             "no shorting_items in 4 of 4 routes (NavigationThing T1 1 -> 0, T2 .9556 -> .9889; clock_cb2 T2 .9912 -> "
             ".9912/1.0); no board has more DRC entries in total (clock_cb2 silk_over_copper 199 -> 200, "
             "NavigationThing silk_overlap 25 -> 28 per type: cosmetic). PENDING: no Referee result. ") + d["note"]
p.write_text(json.dumps(d))
card = {
    "run_id": "2026-10-12-builder-pcb-3cxy-01", "role": "builder", "task": "pcb-3cxy",
    "hypothesis": ("placer --copper-contact (placement-v6) leaves 0 shorting_items on clock_cb2 and 0 text clearance "
                   "entries on NavigationThing before routing, with P0 35 of 35 and 34 of 34, no board with more DRC "
                   "entries, switch off = v4's positions"),
    "commit": "uncommitted (driver commits the step); base 657980d",
    "config": {"commands": ["python3 scripts/pv6_run.py runs/builder/placement-v6/v2 v2 1",
                            "python3 scripts/pv6_run.py runs/builder/placement-v6/v1 v1 1",
                            "python3 scripts/pv6_table.py", "python3 scripts/pv6_route.py clock_cb2 NavigationThing_NavigationThing",
                            "python3 scripts/pv6_routetable.py", "tools/q uv run pytest -q tests/test_placer_contact.py"],
               "pinning": "os.sched_setaffinity CPUs 8-15,24-31, 4 at a time"},
    "dataset": "data/manifests/place-v2.json (35 boards) and place-v1.json (34), stored v4 inputs under runs/eval",
    "seeds": [0], "budget": {"wall_s": 1800, "gpu_h": 0}, "used": {"wall_s": 600, "gpu_h": 0},
    "outputs": ["runs/builder/placement-v6/README.md", "runs/builder/placement-v6/table.md",
                "runs/builder/placement-v6/route_table.md", "router/candidates/placement.json",
                "tests/test_placer_contact.py"],
    "informational_metrics": {"P0_v2": "35 of 35", "P0_v1": "34 of 34", "changed_v2": 2, "changed_v1": 0,
                              "shorts_clock_cb2": [5, 0], "clearance_nav": [3, 0], "routes": 4, "routed_T1_0": 4},
    "status": "done",
}
(R / "registry/runs/2026-10-12-builder-pcb-3cxy-01.json").write_text(json.dumps(card))
print("registered v6")
