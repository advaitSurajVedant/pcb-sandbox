import json
p = "/tmp/claude-1000/stages.json"
d = json.load(open(p))
for s in d:
    if s["id"] == "trunks":
        s["params"]["E329_PLAN_DIR"] = "data/trunks"  # the code default is now data/trunks-v62; v63 keeps v61's plans
    if s["id"] == "freerouting":
        s["does"] += " If it exits with no session file, run it once more on the same DSN for the time left; if that also fails, keep the input board (never exit 2)."
        s.setdefault("params", {})["no_session_retry"] = True
        s["params"]["no_session_fallback"] = "input board"
json.dump(d, open(p, "w"), indent=1)
