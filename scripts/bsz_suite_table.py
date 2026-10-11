"""pcb-bsz step 2c: suite.tsv = per changed board v5 (my routing, r1) beside the Referee's stored v4 row. Informational."""
import json
from pathlib import Path

S = Path("runs/builder/placement-v5-motor/suite")
v4 = {}
for ln in open("runs/eval/placement-v4-place-v1-p1/place-v1/rows.jsonl"):
    r = json.loads(ln)
    v4[r["board"]] = r
pl = {}
for ln in open(S / "place.jsonl"):
    r = json.loads(ln)
    pl[r["board"]] = r
v5 = {}
for ln in open(S / "routes.jsonl"):
    r = json.loads(ln)
    if r["run"] == "r1":
        v5[r["trial"]] = r
rows = ["board\tv4_T2\tv4_open\tv4_T3\tv4_clean\tv4_wall\tv5_T2\tv5_open\tv5_T3\tv5_clean\tv5_wall\tv5_T1\tv5_load\tnote"]
tot4 = tot5 = 0.0
for b, p in pl.items():
    if not p["changed"]:
        continue
    t = v4[b]["tiers"]
    d = t["detail"]
    r = v5.get(b, {})
    c5 = bool(r.get("T0")) and r.get("T1") == 0 and r.get("T2") == 1.0 and r.get("T3") == 0
    note = ""
    if t["T2_legal_completion"] >= 1 and r.get("T2", 0) < 1:
        note = "BELOW1"
    elif r.get("T2", 0) > t["T2_legal_completion"]:
        note = "up"
    elif r.get("T2", 0) < t["T2_legal_completion"]:
        note = "down"
    tot4 += t["T2_legal_completion"]
    tot5 += r.get("T2", 0)
    rows.append("\t".join(map(str, [b, round(t["T2_legal_completion"], 4), d.get("unconnected_legal"), t["T3_drc_errors"],
                                    t["clean_pass"], round(v4[b]["router"]["wall_s"], 1), r.get("T2"), r.get("open"),
                                    r.get("T3"), c5, r.get("wall_s"), r.get("T1"), r.get("load"), note])))
(S / "suite.tsv").write_text("\n".join(rows) + "\n")
body = [x.split("\t") for x in rows[1:]]
print(json.dumps(dict(changed=len(body), sumT2_v4=round(tot4, 4), sumT2_v5=round(tot5, 4),
                      below1=[x[0][:20] for x in body if x[-1] == "BELOW1"],
                      up=sum(x[-1] == "up" for x in body), down=[x[0][:20] for x in body if x[-1] == "down"],
                      T1_nonzero=[x[0][:20] for x in body if x[11] != "0"],
                      T3_worse=[(x[0][:14], x[3], x[8]) for x in body if x[8] not in ("None",) and int(x[8]) > int(x[3])],
                      T3_better=[(x[0][:14], x[3], x[8]) for x in body if x[8] not in ("None",) and int(x[8]) < int(x[3])],
                      clean_changed=[(x[0][:14], x[4], x[9]) for x in body if x[4] != x[9]])))
