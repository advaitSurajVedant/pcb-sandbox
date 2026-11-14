"""E538 (e): per board min_copper_edge_clearance as the finisher sees it; and P8000 tier before/after."""
import sys, json, glob
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router.learn.viaspot import stage as S  # noqa: E402

A = S._autopsy()
for t in ("t2", "t3"):
    d = json.load(open(R / f"runs/builder/e538/P8000_WDC_Em-{t}/result.json"))
    b, a = d["before"], d["after"]
    print("P8000", t, "unc", b["unc"], a["unc"], "T1", b["T1"], a["T1"], "T3", b["T3"], a["T3"], "same types", b["types"] == a["types"])
for run in ("t1",):
    for inp in sorted(glob.glob(str(R / f"runs/eval/fr-keepout@v70-e14-{run}/dev-v2-rs2/*/s0/input.kicad_pcb"))):
        try:
            r = A.board_rules(inp, None)
            pro = Path(inp).with_suffix(".kicad_pro")
            pj = json.load(open(pro)) if pro.exists() else {}
            raw = pj.get("board", {}).get("design_settings", {}).get("rules", {}).get("min_copper_edge_clearance")
            print(Path(inp).parts[-3][9:30], "edge", r.get("min_copper_edge_clearance"), "pro", raw)
        except Exception as e:  # noqa: BLE001
            print(Path(inp).parts[-3][:25], "err", str(e)[:60])
