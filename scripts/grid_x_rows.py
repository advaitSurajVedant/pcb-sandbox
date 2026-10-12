"""pcb-2cs8 helper: list the stored pcb-koml rows (dir, witness, replays) in one line each; -v: keys of the first replay."""
import glob
import json
import sys

for f in sorted(glob.glob("runs/builder/fb-deleted/rows/*.json")):
    r = json.load(open(f))
    print(r["suite"], r["board"], r["dir"], r["witness"], r.get("deadline_s"), r.get("rebuilt"), r.get("record_before"),
          [(x.get("s"), x.get("before"), x.get("after"), x.get("last_batch")) for x in r.get("replays", [])])
    if "-v" in sys.argv and r.get("replays"):
        print("  ", {k: v for k, v in r["replays"][0].items() if k != "groups"})
