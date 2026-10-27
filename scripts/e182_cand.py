import json
p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
c = d["command"]
c[c.index("router.fr_keepout")] = "router.fr_keepout.e182_both"
d["command"] = [x for x in c if x != "--e108-time"]  # v53 is v40's command (no --e108-time), run both ways
d["note"] = ("v53 (E182): Router v40's command run both ways: module router.fr_keepout.e182_both starts v40 (PCB_WITH_RULES=1) and "
             "the via-free plan (PCB_WITH_RULES=1 PCB_E181_PLAN_ONLY=1) side by side, each with the whole budget minus a 3% scoring reserve "
             "(30-120 s), and keeps the poured board with fewer shorts, then rule errors, then opens (ties keep v40). Two Freerouting processes per board. "
             "Older: " + d["note"])
json.dump(d, open(p, "w"))
