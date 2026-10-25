"""E099: write the v49 candidate file and edit the stages map (argv[1] = stages json)."""
import json
import sys

p = "router/candidates/fr-keepout.json"
c = json.load(open(p))
c["command"] = c["command"] + ["--time-shares"]
c["version"] = 49
c["note"] = ("v49 (pcb-fmhl, E099): v48 plus --time-shares: every fixed limit becomes max(old, old/300 x budget_s) "
             "(reroute Freerouting run 120 s, grid fallback 40 s a connection, rip-up tries 90/120 s, grid rip-up 120 s) and "
             "the loops with a fixed count (reroute 3 rounds, fallback 60 tries, rip-up 6 targets) go on while they make "
             "progress (stop after 2 rounds without gain, or at the budget). Freerouting settings unchanged. Older notes: "
             + c["note"])
json.dump(c, open(p, "w"))
s = json.load(open(sys.argv[1]))
for st in s:
    pr = st.setdefault("params", {})
    if st["id"] == "reroute":
        pr["max_fr_s"] = "40% of the board's budget (at least 120)"
        st["loop"] = {"back_to": "reroute", "over": "rounds", "until": "2 rounds in a row gain nothing, or time out", "max": 40}
    if st["id"] == "fallback":
        pr["per_connection_s"] = "13% of the board's budget (at least 40)"
        pr["max_tries"] = "60, then on while one of the last 2 batches gained"
    if st["id"] == "fr-ripup":
        pr["try_s"] = "30-40% of the board's budget (at least 90/120)"
        pr["max_targets"] = "6, then on while one of the last 2 targets was kept"
print([x["id"] for x in s])
json.dump(s, open(sys.argv[1], "w"), indent=1)
