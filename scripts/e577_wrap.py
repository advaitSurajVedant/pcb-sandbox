"""E577: build the DSN the wrapper hands Freerouting (default path of _route) for a board; keep it beside the plain export."""
import sys, shutil, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.fr_keepout import keepout, rules as board_rules
from eval import kicad_py, sexpr

inp = Path(sys.argv[1]).resolve()
w = Path(sys.argv[2])
w.mkdir(parents=True, exist_ok=True)
b = w / "board.kicad_pcb"
shutil.copyfile(inp, b)
for e in (".kicad_pro", ".kicad_dru"):
    if inp.with_suffix(e).exists():
        shutil.copyfile(inp.with_suffix(e), b.with_suffix(e))
dsn = w / "plain.dsn"
kicad_py.run("export-dsn", b, dsn)
tree = sexpr.parse_file(inp)
items = keepout.netless_items(tree)
minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
t, n1 = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(tree))
t, n2 = keepout.power_layers_to_signal(t)
t = keepout.clamp_dsn(keepout.patch_dsn(t, items), minima)
t, n3 = keepout.inflate_edge_keepouts(t, minima.get("min_copper_edge_clearance", 0))
t, n4 = board_rules.apply_board_rules(t, tree, minima)
(w / "wrapper.dsn").write_text(t)
print(json.dumps({"items": len(items), "permissive_removed": n1, "power_to_signal": n2, "edge_grown": n3, "rules": str(n4)[:200], "minima": minima}))
