import json
import sys
d = json.load(open(sys.argv[1]))
for r in d["runs"]:
    print(r["board"][9:20], r["arm"], r["offered"], r["designer_vias_on_nets"], r["dropped_illegal"], r["dsn_wire_types"],
          r.get("drc_new_types"), r.get("drc_merged"), r.get("opens"), r.get("opens_by_cause"), r.get("offered_kept"))
