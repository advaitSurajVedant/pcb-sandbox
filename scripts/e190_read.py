"""E190 read: the full routes of runs/e143/e190-full-e180off/<board>/ against Router v40 e14 run 1 (summary.json rows).
Per board: open, shorts, DRC errors (metrics.tiers T3_all), wall vs budget, the pass's kept/rejected/no-path. Pre-ruled GO:
Aleste <=53 open, P8000 <=15, wavegen and 74Logic clean, no board's shorts or errors up, wall <= budget x 1.1. One JSON line; full in runs/builder/e190/read.json.
usage: uv run python scripts/e190_read.py [dir=runs/e143/e190-full-e180off]"""
import json, os, sys
os.chdir("/home/advait/pcb-sandbox"); sys.path.insert(0, ".")
D = sys.argv[1] if len(sys.argv) > 1 else "runs/e143/e190-full-e180off"
BASE = "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/summary.json"
SHORT = {"Aleste": "Aleste-520EX_aleste", "P8000": "P8000_WDC_Emulator_P8000_WDC_Emulator", "ExG": "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
         "74Logic": "74Logic_SA_ADC_SA-ADC", "wavegen": "wavegen_waveform-generator"}
base = {}
try:
    for r in json.load(open(BASE))["rows"]:
        t = r.get("tiers") or {}
        base[r["board"]] = dict(open=(t.get("detail") or {}).get("unconnected_legal"), shorts=t.get("T1_shorts"), errors=t.get("T3_all"),
                                wall=r.get("runtime_s"), budget=r.get("budget_s"))
except Exception as e:
    base["error"] = str(e)[:80]
rows, bad = {}, []
for k, n in SHORT.items():
    bid = "pcbench__" + n
    d = os.path.join(D, bid)
    b = base.get(bid, {})
    row = dict(base=b)
    rt = os.path.join(d, "routed.kicad_pcb")
    if not os.path.exists(rt):
        row["status"] = "no routed board yet"; rows[k] = row; continue
    try:
        import shutil
        from eval import metrics
        w = "runs/builder/e190/work/" + k   # the scorer sees the input's rules beside the routed board
        os.makedirs(w, exist_ok=True)
        sf = "runs/structure-freeze/dev-v2-rs2/" + bid   # the scorer's prepared input files (incl. input.designer.json)
        for f in sorted(os.listdir(sf)):
            if f.startswith("input."):
                shutil.copy(os.path.join(sf, f), os.path.join(w, f))
                if not f.endswith(".kicad_pcb"):
                    shutil.copy(os.path.join(sf, f), os.path.join(w, "routed." + f.split("input.", 1)[1]))
        shutil.copy(rt, os.path.join(w, "routed.kicad_pcb"))
        o = metrics.tiers(os.path.join(w, "input.kicad_pcb"), os.path.join(w, "routed.kicad_pcb"), runtime_s=None)
        row["flags"] = o.get("flags"); row["why_flag"] = str((o.get("detail") or {}).get("error") or o.get("error") or {k: v for k, v in (o.get("detail") or {}).items() if "err" in k})[:300]
        row.update(open=o["detail"].get("unconnected_legal"), shorts=o["T1_shorts"], errors=o.get("T3_all"))
    except Exception as e:
        row["error"] = str(e)[:100]
    try:
        lg = json.load(open(os.path.join(d, "log.json")))
        e = lg.get("e190") or {}
        row.update(wall=lg.get("total_s"), budget=lg.get("budget_s"), kept=e.get("kept"), no_path=e.get("no_path"),
                   rejected=e.get("gate_rejected"), pass_s=e.get("s"), stopped=e.get("stopped"))
    except Exception as e:
        row["log_error"] = str(e)[:80]
    rows[k] = row
    if row.get("open") is not None:
        if (row.get("shorts") or 0) > (b.get("shorts") or 0): bad.append(k + ": shorts up")
        if (row.get("errors") or 0) > (b.get("errors") or 0): bad.append(k + ": errors up")
        if row.get("wall") and row.get("budget") and row["wall"] > 1.1 * row["budget"]: bad.append(k + ": wall over budget x1.1")
        if k == "Aleste" and row["open"] > 53: bad.append("Aleste open %s > 53" % row["open"])
        if k == "P8000" and row["open"] > 15: bad.append("P8000 open %s > 15" % row["open"])
        if k in ("wavegen", "74Logic") and row["open"]: bad.append(k + " not clean")
done = [k for k, r in rows.items() if "open" in r]
out = dict(done=done, verdict=("pending" if len(done) < len(SHORT) else ("NO-GO" if bad else "GO")), why=bad, rows=rows)
os.makedirs("runs/builder/e190", exist_ok=True)
json.dump(out, open("runs/builder/e190/read.json", "w"), indent=1)
print(json.dumps(dict(verdict=out["verdict"], done=done, why=bad)))
