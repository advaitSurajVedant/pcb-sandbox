import json
p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
d["command"] = ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}",
                "--grid-net-width", "--reroute-net-width"]
d["version"] = 25
d["note"] = ("v25 (pcb-qckl; fix on the frozen line, the pin stays v21 until the lead's pin rule of PLAN c20261013-174018 reads): "
 "v24's command + `--reroute-net-width` (default off): Freerouting writes some wires a few um narrower than the net's class width "
 "(0.2498 for 0.254, in its own session; the DSN names the right width); the session of the first pass and of the reroute pass is widened "
 "to the DSN class width of each net before import. Informational trial, same 9 place-v2 boards, one route a side: thin pieces under 1B 58 -> 0, "
 "connections closed after deleting 1B-illegal pieces 947 -> 965 of 1063. Word FIXED. runs/builder/v25-trial/. Earlier: ") + d["note"]
json.dump(d, open(p, "w"), indent=1)
