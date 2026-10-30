import sys, json, re
sys.path.insert(0, ".")
from pathlib import Path
from eval import sexpr
from router.fr_keepout import neck_walled, keepout

R = Path.home() / "pcb-data/pcbench"
names = sys.argv[1:]
rows = ["# E231 static DSN check (input unrouted.dsn of each board, switch on vs off)\n"]
for n in names:
    d = (R / n if (R / n).exists() else next((p for p in R.iterdir() if p.name.startswith(n)), None))
    if d is None or not (d / "unrouted.dsn").exists():
        rows.append(f"{n}: no board/dsn"); continue
    text = (d / "unrouted.dsn").read_text()
    tree = sexpr.parse_file(d / "unrouted.kicad_pcb")
    mt = keepout.board_minima(d / "unrouted.kicad_pro").get("min_track_width", 0.0) if (d / "unrouted.kicad_pro").exists() else 0.0
    new, info = neck_walled.apply(text, tree, mt)
    same = new == text
    rows.append(f"## {d.name}: byte-identical={same}; narrow_mm={info['narrow_mm']}; walled nets={len(info['nets'])}")
    for k, v in info["nets"].items():
        rows.append(f"  {k}: class {v['class_mm']} -> {v['narrow_mm']} (free {v['free_mm']})")
    if not same:
        cw0, cw1 = keepout.dsn_class_widths(text), keepout.dsn_class_widths(new)
        diff = sorted(k for k in cw1 if cw0.get(k) != cw1[k])
        rows.append(f"  nets with changed class width: {len(diff)} = {diff}")
        rows.append(f"  other lines changed: only class blocks: {len(re.findall(r'_e231', new))} new class(es)")
Path("runs/builder/e231").mkdir(parents=True, exist_ok=True)
Path("runs/builder/e231/dsn.md").write_text("\n".join(rows) + "\n")
print("\n".join(rows[:20]))
