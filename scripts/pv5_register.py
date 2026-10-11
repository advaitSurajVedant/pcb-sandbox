import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
p = R / "router/candidates/placement.json"
d = json.loads(p.read_text())
assert d["version"] == 4 and "--copper-edge" not in d["command"]
d["command"] = d["command"] + ["--copper-edge"]
d["version"] = 5
d["note"] = ("v5 (pcb-51tf): v4 plus --copper-edge: no pad of a free part ends closer to an outline or hole edge than the "
             "board's copper-to-edge clearance (board setup, m_CopperEdgeClearance; kitspace_aquarius RV1 pad 2 at .445 vs .5, "
             "a123 D703 pads 1 and 2 at .485 vs .5 in v4); a part with no such cell is placed as v4 and counted "
             "(edge_fallback), no room at all falls back to v4's run. Builder informational, placer + p1 P0 check + KiCad "
             "DRC, no routing: P0 34 of 34; copper_edge_clearance items before routing 3 -> 0 (kitspace 1, a123 2); "
             "8 of 34 placements differ from v4; placer <= 3 s; no part needed the fallback. PENDING: no Referee result. "
             "Gain room is rule 2 only (kitspace_aquarius, a123). ") + d["note"]
p.write_text(json.dumps(d))
card = {
    "run_id": "2026-10-11-builder-pcb-51tf-01", "role": "builder", "task": "pcb-51tf",
    "hypothesis": ("placer --copper-edge (placement-v5) leaves 0 copper_edge_clearance items in the placed board of "
                   "kitspace_aquarius and a123-battery-integration_BCM, with P0 34 of 34 on place-v1 and, with the switch "
                   "off, the same footprint positions as the stored v4 boards"),
    "commit": "uncommitted (driver commits the step); base fcca110",
    "config": {"commands": ["python3 scripts/pv5_run.py runs/builder/placement-v5/on 1 (34 boards, 12 s wall)",
                            "python3 scripts/pv5_run.py runs/builder/placement-v5/off 0 <3 boards>",
                            "python3 scripts/pv5_table.py runs/builder/placement-v5/on",
                            "tools/q uv run pytest -q tests/test_placer_edge.py"],
               "pinning": "os.sched_setaffinity CPUs 8-15,24-31, 4 boards at a time, no routing"},
    "dataset": "data/manifests/place-v1.json, 34 boards, stored inputs of runs/eval/placement-v4-place-v1-p1",
    "seeds": [0], "budget": {"wall_s": 600, "gpu_h": 0}, "used": {"wall_s": 120, "gpu_h": 0},
    "outputs": ["runs/builder/placement-v5/README.md", "runs/builder/placement-v5/on/rows.jsonl",
                "runs/builder/placement-v5/off/rows.jsonl", "router/candidates/placement.json",
                "tests/test_placer_edge.py"],
    "informational_metrics": {"P0": "34 of 34", "edge_items_v4": 3, "edge_items_v5": 0, "placements_changed": 8,
                              "fallback_parts": 0, "placer_s_max": 2.9},
    "status": "done",
}
(R / "registry/runs/2026-10-11-builder-pcb-51tf-01.json").write_text(json.dumps(card))
