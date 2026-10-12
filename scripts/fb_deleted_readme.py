"""pcb-koml: reach per class and the README (first line = the word) from runs/builder/fb-deleted/rows + summary.json.
reach(class) = sum over boards and replays of deleted_conn * (groups of the class / all dropped groups) / required,
divided by 56 (dev-v2) or 35 (place-v2). Informational. LED_port-status: deleted_conn = 10 (pre_cleanup open 6 ->
final open 16, pcb-w2nj), required from the stored results row."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/fb-deleted"
RES = {"dev-v2": ROOT / "runs/eval/fr-keepout@v22-e7-c1/dev-v2/results.jsonl",
       "place-v2": ROOT / "runs/eval/placement-v4-place-v2-e7-r1/place-v2/rows.jsonl"}
DEN = {"dev-v2": 56, "place-v2": 35}
req = {}
for s, p in RES.items():
    for ln in p.read_text().splitlines():
        if ln.strip():
            x = json.loads(ln)
            req[(s, x["board"])] = x["tiers"]["detail"]["required"]
summ = json.loads((OUT / "summary.json").read_text())
rows = [json.loads(p.read_text()) for p in sorted((OUT / "rows").glob("*.json"))]
reach = {}
xtypes = {}
perboard = []
for r in rows:
    q = req.get((r["suite"], r["board"]))
    for rp in r["replays"]:
        gs = rp["groups"]
        dc = rp["deleted_conn"] if rp["deleted_conn"] is not None else 10
        c = Counter(g["class"] for g in gs)
        n = sum(c.values())
        perboard.append((r["suite"], r["board"], rp["k"] + 1, dc, n, dict(c), rp.get("end_left_s"), rp["s"], q))
        for k, v in c.items():
            reach.setdefault((r["suite"], rp["k"], k), 0.0)
            reach[(r["suite"], rp["k"], k)] += dc * v / n / q / DEN[r["suite"]]
        for g in gs:
            if g["class"] == "X":
                for t, v in Counter(x["type"] for x in g["viol"]).items():
                    xtypes[t] = xtypes.get(t, 0) + v
word = summ["word"]
L = [f"{word}", "",
     "pcb-koml [measure], informational, no line. 9 boards replayed twice with the stock fallback() (stored run's "
     "fr-work rebuilt with the router's own functions, witness = record fallback.before: 9 of 9 pass, none left out) + "
     "LED_port-status classed from the stored pcb-w2nj pre_cleanup (no new replay; cleanup DRC rounds only).", "",
     "## Class counts (dropped groups; replay 1 / replay 2)"]
for k, v in summ["by_suite"].items():
    L.append(f"- {k}: {v}")
for k, v in summ["per_replay"].items():
    L.append(f"- replay {k}: word {v['word']}, all {v['all']} (R+G {v['RG_all']}), dev-v2 {v['dev-v2']} "
             f"(R+G {v['RG_dev']}), S share {v['S_all']}")
L += ["", "## Cause",
      "R is 0 in every replay (no group is dropped for a rule above the clearance the grid used). "
      "X is the largest class (see below): the fallback's copper is deleted by errors the grid has no model of at "
      "all (solder_mask_bridge between its track and a pad/via mask opening, hole_to_hole): gridroute.py keeps a "
      "copper-to-copper clearance only. G (2nd, place-v2 only, LED_port-status and ThinkerShield/NavigationThing, 1 "
      "dev-v2 board): rect pads' clearance short of the 0.3 mm used by up to 0.15 mm; S only on LED_port-status (a "
      "via of the net against its own added via).",
      f"X violation types over all replays: {xtypes}.", "",
      "## Reach (deleted connections per required, apportioned to classes by group count; summed over boards and "
      "divided by 56 / 35; replay 1 / replay 2)"]
for s in ("dev-v2", "place-v2"):
    for k in ("R", "G", "S", "X", "U"):
        L.append(f"- {s} {k}: {reach.get((s, 0, k), 0):.5f} / {reach.get((s, 1, k), 0):.5f}")
L += ["", "## Per board and replay (suite, board, replay, deleted conn, groups, classes, end_left_s, s, required)"]
for p in perboard:
    L.append("- " + " | ".join(str(x) for x in p))
L += ["", "Boards left out: none. Replays differ from the stored record on some boards (A* timing: e.g. NRC2016 replay 1 "
      "ended at 15 errors, record 11); each replay is read alone as the spec says."]
(OUT / "README.md").write_text("\n".join(L) + "\n")
print(word, json.dumps({f"{s}/{k}": round(v, 5) for (s, kk, k), v in reach.items() if kk == 0}))
print(xtypes)
