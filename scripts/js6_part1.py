import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
runs = {"r1": "e9-r1", "r2": "e9-r2", "r3": "e9-r3", "p34": "e9-pin34-r1"}
D = {}
for k, v in runs.items():
    base = R / ("runs/eval/joint-search-v4-place-v2-rs-" + v + "/place-v2-rs")
    D[k] = {}
    for x in (base / "rows.jsonl").read_text().splitlines():
        r = json.loads(x)
        t = r.get("tiers") or {}
        rj = (t.get("detail") or {}).get("required_joins") or {}
        op = (rj["suite_nets"] - rj.get("made", 0)) if rj.get("suite_nets") is not None else None
        try:
            lg = json.loads((base / r["board"] / "place/placer.log").read_text().strip().splitlines()[-1])
            tr = dict(n=len(lg["trials"]), ret=lg["returned"],
                      maxroute=max(e.get("route_s", 0) for e in lg["trials"]))
        except Exception:
            tr = dict(n="?", ret="?", maxroute="?")
        D[k][r["board"]] = dict(clean=bool(r.get("P0_ok") and t.get("clean_pass")), op=op, **tr)
allb = sorted(D["r1"])


def cl(b):
    return [D[k][b]["clean"] for k in ("r1", "r2", "r3")]


notall = [b for b in allb if not all(cl(b))]
clean_all = [b for b in allb if all(cl(b))]
pref = ("Thinke", "bee-li", "fan_co")
ctrl = [b for b in clean_all if b[:6] in pref] + [b for b in clean_all if b[:6] not in pref][:2]
out = ["# part 1 (informational): js-v4 per board, 3 pin-v21 runs + pin-v34 run (partial: %d boards)" % len(D["p34"]),
       "", "cell = clean (C) or not (x) / open required joins ; trials run, picked state, longest trial route s", "",
       "| board | r1 | r2 | r3 | pin34 |", "|---|---|---|---|---|"]


def cell(k, b):
    d = D[k].get(b)
    if not d:
        return "-"
    return "%s/%s ; %s, %s, %ss" % ("C" if d["clean"] else "x", d["op"], d["n"], d["ret"], d["maxroute"])


for title, bl in (("not clean in every run", notall), ("controls", ctrl)):
    out.append("| **%s** | | | | |" % title)
    for b in bl:
        out.append("| " + b[:40] + " | " + " | ".join(cell(k, b) for k in ("r1", "r2", "r3", "p34")) + " |")
(R / "runs/builder/joint-search-v6/part1.md").write_text("\n".join(out) + "\n")
ch = [(b[:20], D["r1"][b]["clean"], D["p34"][b]["clean"]) for b in D["p34"] if D["p34"][b]["clean"] != D["r1"][b]["clean"]]
print(json.dumps({"notall": len(notall), "p34_boards": len(D["p34"]), "changed_vs_r1": ch}))
