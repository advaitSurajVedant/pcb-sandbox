"""E339 step 1 table from runs/builder/e339/step1/*/info.json -> table.txt"""
import glob
import json
import statistics

rows = []
for f in sorted(glob.glob("runs/builder/e339/step1/*/info.json")):
    d = json.load(open(f))
    sb, sa = d.get("score_before", [0, 0, 0]), d.get("score_after", [0, 0, 0])
    up = d.get("unlocked_per_open") or [0]
    closed = d.get("via_net_opens_closed", 0) if isinstance(d.get("via_opens_after"), int) else 0
    rows.append((d["board"], d["arm"], d["via_opens_before"], closed, d.get("kept"), sb[1], sa[1],
                 d.get("new_shorts"), d.get("new_errors"), d.get("s"), round(statistics.mean(up), 1)))
hdr = "board arm via_opens closed kept opens_before opens_after new_shorts new_err secs unlocked_nets/open"
out = [hdr] + [" ".join(str(x) for x in r) for r in rows]
for a in "MRN":
    cl = sum(r[3] for r in rows if r[1] == a)
    kp = sum(r[3] for r in rows if r[1] == a and r[4])
    out.append(f"arm {a}: closed {cl}, closed-and-kept {kp}")
open("runs/builder/e339/step1/table.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out[-3:]))
