import json
r = json.load(open("runs/builder/e121/read2.json"))
rs = json.load(open("runs/builder/e121/reasons.json"))
out = {"arms": {"0": {"opens_autopsy": 73, "shorts": 0, "drc_errors": 0, "vias_ours": 100, "causes": r["arm0"]["autopsy"]["classes"]},
                "3": {"opens_autopsy": 33, "opens_scorer": 31, "shorts": 0, "drc_errors": 0, "vias_ours": 175,
                      "causes": r["arm3"]["autopsy"]["classes"]}},
       "stage_done_of_conns": {"arm0": "166/249 import..stitch, 176 from fallback", "arm3": "124/174 import, 116 legalize, 131 reroute, 141 from fallback"},
       "unlaid_reasons_rerun": rs["counts"],
       "note": "rerun differs slightly from the job (made 73 vs 75; frees_room 2 appeared); 20 nets had no lane drawn (stub_fail_tail 61 conns), 2 yielded"}
json.dump(out, open("runs/builder/e121/handoff.json", "w"), indent=1)
print(out)
