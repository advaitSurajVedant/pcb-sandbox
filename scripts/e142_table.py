"""E142 step 2: per board bundles / nets planned / nets enforced (nets that land in a split DSN class). usage: e142_table.py name..."""
import sys, json, shutil
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "scripts"))
from eval import kicad_py
from router.fr_keepout import e142_layers
import e142_plan
out = []
for name in sys.argv[1:]:
    inp = Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
    w = root / "runs/builder/e142" / ("tab-" + name); w.mkdir(parents=True, exist_ok=True)
    b = w / "board.kicad_pcb"; shutil.copyfile(inp, b)
    try:
        plan, rows = e142_plan.plan_nets(inp)
        kicad_py.run("export-dsn", b, w / "board.dsn")
        _, st = e142_layers.apply((w / "board.dsn").read_text(), plan)
        out.append((name[:34], len(rows), len(plan), st["nets"]))
    except Exception as e:
        out.append((name[:34], "ERR", str(e)[:60], 0))
for r in out: print(*r)
