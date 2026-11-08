"""E464 step 1: per dev board, the v63 floor (mask margin + 0.01 if mask > smallest DSN clearance) and the E464 floor (own rule).
Needs kicad export-dsn per board. Writes runs/builder/e464/floors.json; prints a summary."""
import json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import keepout
from eval import kicad_py, sexpr
from router import e335_lay_search as e5
rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
rows = []
for k in rec:
    b = k.replace("pcbench__", "")
    src, inp = e5.board_paths(b)
    mm = keepout.pad_to_mask_mm(inp)
    pro = inp.with_suffix(".kicad_pro")
    row = dict(board=b, mask=mm)
    if mm:
        with tempfile.TemporaryDirectory(dir=ROOT / "runs") as td:
            td = Path(td)
            import shutil
            shutil.copy(inp, td / "board.kicad_pcb")
            try:
                kicad_py.run("export-dsn", td / "board.kicad_pcb", td / "board.dsn")
                text = (td / "board.dsn").read_text()
                text = keepout.clamp_dsn(keepout.patch_dsn(text, keepout.netless_items(sexpr.parse_file(inp))), keepout.board_minima(pro))
                row.update(c=keepout.smallest_untyped_clearance(text), floor_v63=keepout.mask_clearance_floor(text, mm),
                           floor_e464=keepout.own_rule_floor(text, mm, pro))
            except Exception as e:
                row["err"] = str(e)[:80]
    rows.append(row)
Path(ROOT / "runs/builder/e464").mkdir(parents=True, exist_ok=True)
json.dump(rows, open(ROOT / "runs/builder/e464/floors.json", "w"), indent=1)
aff = [r for r in rows if r.get("floor_v63") and r["floor_e464"] < r["floor_v63"]]
print(len(rows), "boards; v63 floor active:", sum(bool(r.get("floor_v63")) for r in rows), "; lowered by E464:", len(aff), "; errs:", sum("err" in r for r in rows))
for r in aff: print(r["board"][:36], r["mask"], r["c"], r["floor_v63"], "->", r["floor_e464"])
