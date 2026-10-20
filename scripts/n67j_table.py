import json, re, sys
from pathlib import Path
sys.path.insert(0, ".")
from eval import metrics
W = Path("runs/builder/pcb-n67j/out600_work")
rows = {}
for l in open("runs/builder/pcb-n67j/out600.jsonl"):
    d = json.loads(l)
    rows[d["board"]] = d
old = {}
for r in (1, 2, 3):
    for l in open(f"runs/eval/fr-keepout@v34-e9-r{r}/dev-v2-rs/results.jsonl"):
        d = json.loads(l)
        t = d["tiers"]
        rj = t["detail"].get("required_joins") or {}
        old.setdefault(d["board"], []).append((bool(t["clean_pass"]), rj.get("suite_nets", 0) - rj.get("made", 0), t["T3_drc_errors"]))
pat = re.compile(r"pass #(\d+) .*?\((\d+) unrouted and (\d+) violation")
out = []
for b, r in rows.items():
    d = W / b
    ser = {}
    for fl in sorted((d / "fr-work").glob("freerouting*.log")):
        s = [int(m.group(2)) for m in pat.finditer(fl.read_text())]
        if s:
            ser[fl.name] = s
    last = ser[max(ser, key=lambda k: len(ser[k]))] if ser else []
    log = (d / "candidate.log").read_text()
    m = re.search(r"^\{.*\}$", log, re.M)
    try:
        info = json.loads(m.group(0)) if m else {}
    except Exception:
        info = {}
    et = {}
    if r["errors"]:
        t = metrics.tiers(Path("runs/builder/pcb-n67j/cases_e10/%s/input.kicad_pcb" % b), d / "routed.kicad_pcb", reference=None)
        et = t["detail"].get("error_types")
    o = old.get(b, [])
    out.append(dict(board=b[9:], c300=[x[0] for x in o], o300=[x[1] for x in o], e300=[x[2] for x in o],
                    clean600=r["clean"], opens600=r["opens"], err600=r["errors"], err_types=et, wall=r["wall"],
                    fr_series=ser, stage_s={k: (info.get(k) or {}).get("s") for k in ("reroute", "fallback")},
                    fr_cap=info.get("freerouting_cap_s"),
                    fr_last_flat2=(len(last) >= 3 and last[-1] == last[-2] == last[-3]),
                    fr_last_drop=(last[0] - last[-1]) if last else None))
json.dump(out, open("runs/builder/pcb-n67j/table.json", "w"), indent=1)
with open("runs/builder/pcb-n67j/table.md", "w") as f:
    f.write("| board | 300s clean | 300s opens | 600s clean | opens | err | err types | FR passes | flat last2 |\n|-|-|-|-|-|-|-|-|-|\n")
    for x in out:
        k = max(x["fr_series"], key=lambda k: len(x["fr_series"][k])) if x["fr_series"] else None
        s = x["fr_series"][k] if k else []
        f.write("| %s | %s/3 | %s | %s | %s | %s | %s | %dp %s..%s | %s |\n" % (x["board"][:28], sum(x["c300"]), x["o300"], x["clean600"], x["opens600"], x["err600"], x["err_types"], len(s), s[:1], s[-3:], x["fr_last_flat2"]))
print(len(out))
