import json, os
p = os.environ["TMPDIR"] + "/s.json"
d = json.load(open(p))
d.append({"id": "own_finisher", "label": "Own finisher: last try on the open connections", "kind": "repair",
 "does": "Our two-layer search (round 1 + round 4) lays each still-open connection on the final copper, keeping the board edge clearance; a wire stays only if batch DRC shows 0 new shorts and 0 new errors. No-op with no open connection.",
 "params": {"env": "PCB_OWN_FINISHER=1 PCB_FINISHER_R4=1 PCB_FIN_STATIC=1", "time_share": "2% of the budget, at least 20 s, at most 120 s, taken off the budget before the router starts (Freerouting's job_timeout and the last pass see budget minus it)", "gate": "0 new shorts, 0 new DRC errors, opens fall"}})
json.dump(d, open(p, "w"))
