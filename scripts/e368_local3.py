"""E368 local3 report: per board plain (e360 row) vs PICK lay kept mm, arm counts, secs."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
B = ["Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v1", "kitspace_d20_tri_r0.2", "headstage-adapter_headstage_adapter"]
rows = [json.loads(l) for l in open(R / "runs/builder/e368/local/rows.jsonl") if l.strip()]
pl = {}
for l in open(R / "runs/builder/e360/lay/rows.jsonl"):
    if l.strip():
        r = json.loads(l)
        pl.setdefault(r["board"], {})[r.get("arm")] = r
print("| board | other arms kept mm | pick-lay mm | groups | reserved kept | plain kept | secs res | secs plain |")
for b in B:
    p = [r for r in rows if r["board"] == b]
    if not p:
        print(b, "no row")
        continue
    p = p[-1]
    arms = {k: v.get("kept_mm") for k, v in pl.get(b, {}).items()}
    nres = npl = 0
    sr = sp = 0.0
    for f in (R / "runs/builder/e368/local/work" / b).rglob("lay.json"):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        gs = d.get("groups", []) if isinstance(d, dict) else d
        for g in gs:
            e = g.get("e368") if isinstance(g, dict) else None
            if e:
                if e["arm"] == "reserved":
                    nres += 1
                else:
                    npl += 1
                sr += e.get("s_res", 0)
                sp += e.get("s_plain", 0)
    print("|", b[:30], "|", arms, "|", p["kept_mm"], "|", p["groups_laid"], "/", p["groups"], "|", nres, "|", npl, "|", round(sr), "|", round(sp), "|")
