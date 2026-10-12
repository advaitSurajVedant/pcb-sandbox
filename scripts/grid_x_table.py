"""pcb-2cs8: table.tsv + summary.json from runs/builder/grid-x/rows (patched) and runs/builder/fb-deleted/rows (stock).
Prints one JSON summary line. Informational."""
import glob
import json
import os
import statistics
from collections import Counter

G = "runs/builder/grid-x"
S = "runs/builder/fb-deleted/rows"
rows = []
for f in sorted(glob.glob(G + "/rows/*.json")):
    r = json.load(open(f))
    r["_src"] = "grid-x"
    rows.append(r)
for f in sorted(glob.glob(S + "/*.json")):
    r = json.load(open(f))
    r["gridx"], r["tag"], r["_src"] = "", "stock-koml", "fb-deleted"
    rows.append(r)

hdr = ["suite", "board", "tag", "GRIDX", "src", "rep", "connections", "before", "last_batch", "after", "closed_batches",
       "cleanup_dropped", "dropped_types", "s"]
lines = ["\t".join(hdr)]
tot = {}
for fb in glob.glob("runs/builder/grid-x/total/*.json"):
    pass
for r in rows:
    conn = r.get("connections")
    for x in r.get("replays", []):
        lb, af, be = x.get("last_batch"), x.get("after"), x.get("before")
        closed = (be[1] - lb[1]) if be and lb else None
        types = Counter()
        for g in x.get("groups", []):
            for v in g.get("viol", []):
                types[v.get("type")] += 1
        lines.append("\t".join(str(v) for v in [r["suite"], r["board"], r["tag"], r["gridx"], r["_src"], x.get("k"),
                                                 conn, be, lb, af, closed, x.get("deleted_conn"), dict(types), x.get("s")]))
open(G + "/table.tsv", "w").write("\n".join(lines) + "\n")

conn = json.load(open(G + "/connections.json"))
BOARDS = ["pcbench__mearm-base-pcb_ServoPCB", "pcbench__NRC2016_usb_sio", "pcbench__ThinkerShield_ThinkerShield",
          "rgb-strip-controller__autosave-rgb-strip", "LiPoSensor_lipo_sensor", "LED_port-status_LED_port-status"]


def reps_of(board, pred):
    out = []
    for r in rows:
        if r["board"] == board and pred(r):
            out.extend(r.get("replays", []))
    return [x for x in out if x.get("after")]


per = {}
for b in BOARDS:
    stock = reps_of(b, lambda r: r["tag"] in ("stock-koml", "stock"))
    pat = reps_of(b, lambda r: r["gridx"] == "ARC,HOLE,MASK")
    so = sorted(x["after"][1] for x in stock)
    po = sorted(x["after"][1] for x in pat)
    pm = statistics.median(po) if len(pat) >= 3 else max(po)
    se = max(x["after"][2] for x in stock)
    ss = max(x["after"][0] for x in stock)
    n = conn[b]
    worse = (max(po) > so[-1]) or any(x["after"][0] > 0 for x in pat) or max(x["after"][2] for x in pat) > se
    per[b] = {"connections": n, "stock_open": so, "patched_open": po, "patched_used": pm,
              "stock_best_open": so[0], "share": round((so[0] - pm) / n, 4),
              "stock_errors_max": se, "patched_errors": [x["after"][2] for x in pat],
              "patched_shorts": [x["after"][0] for x in pat], "no_worse_violated": worse,
              "patched_dropped_types": sorted({t for x in pat for g in x.get("groups", []) for v in g.get("viol", [])
                                               for t in [v.get("type")]})}
no_worse = not any(v["no_worse_violated"] for v in per.values())
m, rg = per[BOARDS[0]]["share"], per[BOARDS[3]]["share"]
if m >= 0.10 and no_worse:
    word = "FIX-CLOSES"
elif m < 0.10 and rg >= 0.10 and no_worse:
    word = "PLACE-ONLY"
elif (m >= 0.10 or rg >= 0.10) and not no_worse:
    word = "WORSE"
else:
    word = "NO-PATH"
json.dump({"word": word, "no_worse": no_worse, "per_board": per}, open(G + "/summary.json", "w"), indent=1)
print(len(lines) - 1, "rows;", word, "no_worse", no_worse, {b[:12]: (v["stock_open"], v["patched_open"], v["share"]) for b, v in per.items()})
