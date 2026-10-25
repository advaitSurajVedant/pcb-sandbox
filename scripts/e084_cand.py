import json
p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
d["command"] = ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}",
                "--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
                "--dangling-clean", "--power-pour-after", "--retry-left", "--learned-vias"]
d["note"] = ("v51 (pcb-1voz, E084): Router v40's command plus --learned-vias: right after v40's grid fallback, the "
             "grouped-via finisher closes via-cause opens with via spots chosen by the E076 network (computed live on CPU; "
             "model runs/builder/e076/train/t1/model.pt sha256 ebe3e34f...1420); kept only if shorts, opens, errors do not "
             "rise. Nothing else changes (no --board-rules, no --time-shares). Older notes: " + d["note"])
d["version"] = 51
json.dump(d, open(p, "w"))
