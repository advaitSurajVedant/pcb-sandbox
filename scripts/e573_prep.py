"""E573 prep: one board of runs/e573/candidates.json -> runs/e573/boards/pcbench__<name>/ with input.* (upgraded, copper
stripped, rule set), designer.kicad_pcb (upgraded raw), prep.json (designer DRC under the board's rules, required, budget).
usage: e573_prep.py <name> ...   Prints one JSON row per board."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import budget, connectivity, drc, kicad_py, rulesets  # noqa: E402
from eval.suites import build  # noqa: E402


def prep(name):
    bid = "pcbench__" + name
    D = ROOT / "runs/e573/boards" / bid
    D.mkdir(parents=True, exist_ok=True)
    row = dict(id=bid)
    try:
        with tempfile.TemporaryDirectory(prefix="e573-") as td:
            src = Path(td) / "src.kicad_pcb"
            shutil.copyfile(Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb", src)
            case = Path(td) / "case"
            row["case"] = build.make_case(src, case)["stats"]
            for f in ("input.kicad_pcb", "input.kicad_pro", "reference.kicad_pcb"):
                if (case / f).is_file():
                    shutil.copyfile(case / f, D / f)
        raw = ROOT / "runs/fixtures" / name / "raw.kicad_pcb"
        x = kicad_py.run("resave", str(raw), str(D / "designer.kicad_pcb"), timeout=300)
        if not (x.get("ok") and (D / "designer.kicad_pcb").exists()):
            row["err"] = "designer resave"
            return row
        inp = D / "input.kicad_pcb"
        pro, dru, rec = rulesets.make(inp, D / "input.kicad_pro", rulesets.designer_sets(raw))
        (D / "input.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
        (D / "input.kicad_dru").write_text(dru)
        (D / "input.rules.json").write_text(json.dumps(rec, indent=1) + "\n")
        row["band"] = rec.get("band")
        row["pads"] = rec.get("pads")
        r = drc.run(D / "designer.kicad_pcb", rules_from=inp)
        row["designer_drc"] = dict((k, r.get(k)) for k in ("unconnected", "errors", "by_type") if k in r)
        row["budget"] = budget.for_input(inp)
        row["required_list"] = connectivity.write_list(bid, inp, D.parent)
        (D / "prep.json").write_text(json.dumps(row, indent=1, default=str))
    except Exception as e:  # noqa: BLE001
        row["err"] = repr(e)[:300]
    return row


if __name__ == "__main__":
    for n in sys.argv[1:]:
        print(json.dumps(prep(n), default=str)[:1500])
