import json
p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
d["command"] = ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}", "--grid-net-width"]
d["version"] = 24
d["note"] = ("v24 (pcb-rk3p; fix on the frozen line, the pin stays v21 until the PLAN rules): the pin's command (v21's) + `--grid-net-width` "
 "(default off): the grid fallback draws every piece of a net at that net's class width from the rule file (pattern-assigned classes included), never thinner; "
 "a connection that does not fit stays open. NOT v23's command (no --mask-clearance, no --grid-rules). Informational trial, 9 boards with thin nets, one route a side: "
 "thin pieces under 1B 419 -> 58 (grid fallback 365 -> 0; the reroute stage's 58 stay), connections closed after deleting 1B-illegal pieces 928 -> 947 of 1063, "
 "under 1A 966 -> 963. Word FIXED. runs/builder/v24-trial/. Earlier: ") + d["note"]
json.dump(d, open(p, "w"), indent=1)
