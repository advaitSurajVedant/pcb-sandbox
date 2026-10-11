"""pcb-bq5 step 2: G1 to G5 over runs/builder/joint-search-v2-reg (informational). Prints one JSON line."""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
D = R / (sys.argv[1] if len(sys.argv) > 1 else "runs/builder/joint-search-v2-reg")
V4 = {}
for s in ("", "-aa2", "-aa3"):
    for ln in open(R / ("runs/eval/placement-v4-place-v1-p1%s/place-v1/rows.jsonl" % s)):
        r = json.loads(ln)
        t = r["tiers"]
        V4.setdefault(r["board"], []).append((t["T2_legal_completion"], t.get("clean_pass")))
ids = json.loads((R / "eval/suites/place-v1.json").read_text())["ids"]
o = {"g1_bad": [], "killed": [], "g3_bad": [], "g4_bad": [], "changed": [], "t2_above_mean": [],
     "clean_new": [], "clean_lost": []}
L = []
for b in ids:
    j = json.loads((D / b / "log.json").read_text())
    if not (j.get("p0") is True and j.get("has_track_or_via") is False):
        o["g1_bad"].append(b)
    L.append((j["wall_s"], b))
    for t in j["trials"]:
        if t.get("killed"):
            o["killed"].append((b, t["setting"]))
    v0 = j["trials"][0]["value"]
    if j.get("value") and tuple(j["value"]) > tuple(v0):
        o["g3_bad"].append(b)
    rj = D / b / "e2e-returned/row.json"
    if rj.exists():
        e = json.loads(rj.read_text())
        o["changed"].append(b)
        lo = min(x[0] for x in V4[b])
        mean = sum(x[0] for x in V4[b]) / 3
        if not (e.get("T0") is True and e.get("T1") == 0 and e.get("T2", 0) >= lo):
            o["g4_bad"].append(b)
        if e.get("T2", 0) > mean:
            o["t2_above_mean"].append(b)
        cl = [x[1] for x in V4[b]]
        if e.get("clean") and not any(cl):
            o["clean_new"].append(b)
        if not e.get("clean") and all(cl):
            o["clean_lost"].append(b)
o["longest5"] = sorted(L, reverse=True)[:5]
o["n"] = len(ids)
print(json.dumps(o))
