"""pcb-no12: build runs/builder/grid-v23b/r3.json from grid-v23 rows (tag n12a + re-runs n12off/n12b) and print a summary."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / "runs/builder/grid-v23"


def rows(tag, b):
    f = O / "rows" / f"{b['suite']}__{b['board']}__{tag}.json"
    return [x["after"] for x in json.loads(f.read_text())["replays"] if x.get("after")] if f.exists() else []


res, cnt = [], {}
for b in json.loads((O / "boards.json").read_text()):
    on = rows("n12a", b) + rows("n12b", b)
    off = rows("n12off", b)
    st = b["after"]
    best = min(on)
    s = "SAME" if best == st else "BETTER" if best < st else "CHECK"
    if s == "CHECK":
        worst_off = max(off + [st]) if off else st
        s = "NOT-WORSE (re-run)" if best <= worst_off else "WORSE"
    res.append({"suite": b["suite"], "board": b["board"], "stopped": b.get("stopped"), "stored_after": st, "on": on,
                "off": off, "status": s, "open_gain": st[1] - best[1]})
    cnt[s] = cnt.get(s, 0) + 1
(R / "runs/builder/grid-v23b/r3.json").write_text(json.dumps(res, indent=1))
print(json.dumps(cnt))
for r in res:
    if r["status"] != "SAME" or r["stopped"]:
        print(r["suite"][:3], r["board"][:44], r["status"], r["stored_after"], r["on"], r["off"], "T" if r["stopped"] else "")
