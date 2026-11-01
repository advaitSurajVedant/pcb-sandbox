import json, importlib.util
from pathlib import Path

sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sp.loader.exec_module(A)
runs = {"v9": "joint-search-v9-place-v2-rs2-e14-pin40-r1",
        "v5": "joint-search-v5-place-v2-rs2-e12-pin40-r1",
        "v8": "joint-search-v8-place-v2-rs2-e14-pin40-r1"}
out = {}
for k, run in runs.items():
    d = Path("runs/eval") / run / "place-v2-rs2"
    for line in open(d / "rows.jsonl"):
        r = json.loads(line)
        b = r["board"]
        t = r.get("tiers") or {}
        det = t.get("detail") or {}
        e = {"opens": det.get("unconnected_legal"), "evaluator": t.get("evaluator"),
             "rule_set": det.get("rule_set"), "left_out": det.get("left_out")}
        bd = d / b
        if e["opens"] and k != "v8" and (bd / "routed.kicad_pcb").exists():
            try:
                a = A.autopsy(str(bd / "routed.kicad_pcb"), str(bd / "placed.kicad_pcb"))
                c = {}
                for o in a.get("list") or []:
                    cz = o.get("class") or o.get("cause") or "?"
                    c[cz] = c.get(cz, 0) + 1
                e["causes"] = c
            except Exception as ex:
                e["err"] = str(ex)[:80]
        out.setdefault(b, {})[k] = e
json.dump(out, open("runs/builder/e309/table.json", "w"), indent=1)
for k in runs:
    tot = sum((v.get(k, {}).get("opens") or 0) for v in out.values())
    cs = {}
    for v in out.values():
        for c, n in (v.get(k, {}).get("causes") or {}).items():
            cs[c] = cs.get(c, 0) + n
    print(k, tot, cs)
