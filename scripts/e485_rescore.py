"""E485 s5 offline re-score of runs/builder/e485/<A|B|C>. No job. Writes runs/builder/e485/rescore.json."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.argv = [sys.argv[0]]
import importlib.util
sp = importlib.util.spec_from_file_location("e485l", ROOT / "router/e485_launch.py")
L = importlib.util.module_from_spec(sp)
sp.loader.exec_module(L)
OUT = ROOT / "runs/builder/e485"
res = {}
for arm in "ABC":
    d = OUT / arm
    t = (d / "autopsy.json").read_text()
    o, i = json.JSONDecoder().raw_decode(t)
    lines = [re.match(r"\s+(\w+)\s+(.+?)\s+([\d.]+) mm\s+at", l) for l in t[i:].splitlines()]
    lines = [m for m in lines if m]
    open_nets = sorted({m.group(2) for m in lines})
    r = dict(opens=o["opens"], classes=o["classes"], vias_total=o["vias"]["ours"], list_n=len(lines), open_nets=open_nets)
    tr = [json.loads(l) for l in (d / "stages/trace.jsonl").read_text().splitlines()]
    for key in ("import", "legalize"):
        f = next(x["file"] for x in tr if key in x["stage"])
        r[key] = L.board_stats(d / "stages" / f)
        r[key]["chk_hits"] = L.checker(L.board_bus_plan(d / "stages" / f, arm + "-" + key), "e485_%s_%s" % (arm, key))
    fin = d / "routed.kicad_pcb"
    r["final"] = L.board_stats(fin)
    r["final"]["chk_hits"] = L.checker(L.board_bus_plan(fin, arm + "-final"), "e485_%s_final" % arm)
    if arm != "A":
        cr = set(L.crossers(arm, fin))
        r["crossers_final"] = len(cr)
        r["crossers_open_n"] = len(cr & set(open_nets))
        r["via_opens_on_crossers"] = sum(1 for m in lines if m.group(1) == "via" and m.group(2) in cr)
        r["opens_on_crossers"] = sum(1 for m in lines if m.group(2) in cr)
        r["crossers_planned"] = len((OUT / ("crossers_%s.txt" % arm)).read_text().split("\n")) - 1
    try:
        from eval import drc, metrics
        s = drc.run(fin, rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY)
        r["drc"] = s
    except Exception as e:
        r["drc_err"] = str(e)[:150]
    res[arm] = r
(OUT / "rescore.json").write_text(json.dumps(res, indent=1, default=str))
for a, r in res.items():
    print(a, r["opens"], r["classes"], r["vias_total"], "imp", r["import"]["sbs_mm"], "leg", r["legalize"]["sbs_mm"], "fin", r["final"]["sbs_mm"],
          "busvias", r["import"]["vias"], r["final"]["vias"], "chk", r["import"]["chk_hits"], r["final"]["chk_hits"],
          "cross", r.get("crossers_final"), r.get("crossers_open_n"), r.get("via_opens_on_crossers"), "drc", str(r.get("drc", r.get("drc_err")))[:150])
