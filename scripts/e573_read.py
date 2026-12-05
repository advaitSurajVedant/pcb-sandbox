"""E573 read: B1 table, B3 DRC by type ours v designer (same input rules), B4 via/bundle lines. Writes runs/e573/read.json."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc  # noqa: E402
import importlib.util  # noqa: E402
_sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
AP = importlib.util.module_from_spec(_sp)
sys.modules["autopsy"] = AP
_sp.loader.exec_module(AP)

out = ROOT / "runs/e573/out"
bd = ROOT / "runs/e573/boards"


def ty(s):
    return {t: sum(v for k, v in c.items() if k == "error") for t, c in s["by_type"].items()}


res = {}
for row in map(json.loads, (out / "rows.jsonl").read_text().splitlines()):
    i = row["id"]
    o = out / i / "routed.kicad_pcb"
    r = dict(band=row["band"], opens=row.get("opens"), errors=row.get("errors"), shorts=row.get("shorts"),
             causes=row.get("causes"), runtime_s=row["runtime_s"], budget_s=row["budget_s"])
    try:
        a = drc.run(o, rules_from=bd / i / "input.kicad_pcb", timeout=600)
        d = drc.run(bd / i / "designer.kicad_pcb", rules_from=bd / i / "input.kicad_pcb", timeout=600)
        ta, td = ty(a), ty(d)
        r["ours_by_type"] = {t: n for t, n in ta.items() if n}
        r["designer_by_type"] = {t: n for t, n in td.items() if n}
        r["only_ours"] = {t: ta.get(t, 0) - td.get(t, 0) for t in ta if ta.get(t, 0) > td.get(t, 0)}
        r["ours_err"], r["designer_err"] = a["errors"], d["errors"]
    except Exception as e:  # noqa: BLE001
        r["drc_err"] = repr(e)[:150]
    try:
        inp, des = str(bd / i / "input.kicad_pcb"), str(bd / i / "designer.kicad_pcb")
        r["via_plan"] = AP.via_plan_only(str(o), inp, des)
        br = AP.bundles_only(inp, str(o), des)
        r["bundles"] = {k: v for k, v in br.items() if k != "list"}
    except Exception as e:  # noqa: BLE001
        r["autopsy_err"] = repr(e)[:150]
    res[i] = r
(ROOT / "runs/e573/read.json").write_text(json.dumps(res, indent=1))
for i, r in res.items():
    print(i[8:30], r["opens"], r.get("ours_err"), r.get("designer_err"), r.get("only_ours"), r.get("drc_err", ""))
