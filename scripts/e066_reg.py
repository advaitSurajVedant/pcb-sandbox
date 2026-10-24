import json
import subprocess
import sys

cmd = json.loads(subprocess.check_output(["git", "show", "da9944fc:router/candidates/fr-keepout.json"]))
c = dict(cmd)
c["id"] = "bundle-finish"
c["version"] = 1
c["command"] = cmd["command"] + ["--bundle-finish"]
c["note"] = ("bundle-finish v1 (E066): Router v40's command plus --bundle-finish. After v40's whole pipeline, only if the "
             "board still has opens: the bundle finisher (router/bundle_finish, /usr/bin/python3) lays the open connection "
             "on a fine grid, shifting the blocking bundle 0.25 then 0.5 mm (both sides, 4 tries at most) and keeps a step "
             "only if no violation type rises. Hard stop at start+budget-10 s, skipped under 15 s left; any error keeps "
             "v40's board. One 'BUNDLE_FINISH acted= opens_before= opens_after= tries= kept= s= reason=' line per board "
             "on stdout. Informational (stored v40 end boards): Horticulture r1,r2 clean (5 s), r3 unchanged (82 s), "
             "pwm-2420-lus unchanged (43 s), clean board untouched.")
json.dump(c, open("router/candidates/bundle-finish.json", "w"), indent=1)
st = json.load(open(sys.argv[1]))
st.append(dict(id="bundle_finish", label="Close the last open connections by moving bundles aside", kind="repair",
               does="Only if the finished board still has opens: lay each open on a fine grid, shifting the blocking wire bundle 0.25 then 0.5 mm to either side; keep a step only if no DRC violation type rises.",
               params={"shifts_mm": [0.25, 0.5], "sides": 2, "stop_before_cap_s": 10, "min_left_s": 15},
               loop={"back_to": "bundle_finish", "over": "open connections and shifts", "until": "no open left or the stop time", "max": 4}))
json.dump(st, open(sys.argv[1], "w"), indent=1)
