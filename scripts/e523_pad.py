import sys, json
from pathlib import Path
sys.path.insert(0, '.')
from router.fr_keepout import rules as R
from eval import sexpr
E = Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
Path("runs/builder/e523").mkdir(parents=True, exist_ok=True)
rows = {}
for b in sorted(E.glob("*")):
    s = b / "s0"
    inp = s / "input.kicad_pcb"
    dsn = s / "fr-work" / "board.dsn"
    if not (inp.exists() and dsn.exists()):
        continue
    text = dsn.read_text(errors="replace")
    d = R.default_clearance_um(text)
    tree = sexpr.parse_file(inp)
    r = {}
    for ex in (300, 100, 30, 0):
        items, info = R.pad_clearance_items(tree, d, {"F.Cu": "x"}, ex)
        r[ex] = info["pads_with_local_clearance"]
    rows[b.name.split("__", 1)[1][:30]] = dict(default_um=d, pads=r)
json.dump(rows, open("runs/builder/e523/rows.json", "w"), indent=0)
for k, v in rows.items():
    if any(v["pads"].values()) or any(x in k for x in ("ExG", "74Logic", "mppt", "P8000", "Thinker", "AmpOne")):
        print(k, v)
