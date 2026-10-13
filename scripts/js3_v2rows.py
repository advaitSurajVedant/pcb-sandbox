"""Stored joint-search-v2 rows of the 4 CHANGED place-v2 boards (3 Referee runs) -> runs/builder/joint-search-v3-reg/v2_rows.json"""
import json

B = ["NavigationThing_NavigationThing", "VariableGainAmplifier_AnalogFrontEnd", "avr_frs_shield_avr_frs", "clock_cb2"]
out = {}
for n, f in enumerate(["2026-10-12-joint-search-v2-place-v2-e7-run1", "2026-10-13-joint-search-v2-place-v2-e7-run2",
                       "2026-10-13-joint-search-v2-place-v2-e7-run3"], 1):
    d = json.load(open("scoreboard/reports/%s.json" % f))
    for r in d["rows"]:
        nm = str(r.get("board") or r.get("name") or "")
        if nm in B:
            out.setdefault(nm, {})[n] = {k: r.get(k) for k in r if k in (
                "P0_ok", "T0", "T1", "T2", "T3", "clean", "returned", "state", "wall_s", "runtime_s", "T0_integrity_ok")}
json.dump(out, open("runs/builder/joint-search-v3-reg/v2_rows.json", "w"), indent=1)
print(json.dumps(out)[:1800])
print(sorted(d["rows"][0].keys())[:25])
