"""E402 s2: bisect. usage: e402_bisect.py <short> [cap_s] -> runs/builder/e402/<short>/bis/; cumulative stages, FR start count each."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_clip as W  # noqa
import section_route3 as R3  # noqa
import pcbnew  # noqa
from eval import kicad_py, sexpr  # noqa
from router.fr_keepout import keepout, rules  # noqa
from router.fr_keepout.snap_ends import snap_dsn  # noqa

short = sys.argv[1]
cap = int(sys.argv[2]) if len(sys.argv) > 2 else 40
cb = R3.ROOT / "runs/builder/e402" / short / "r1" / "board.kicad_pcb"
w = R3.ROOT / "runs/builder/e402" / short / "bis"
w.mkdir(parents=True, exist_ok=True)
tree = sexpr.parse_file(cb)
minima = keepout.board_minima(Path(cb).with_suffix(".kicad_pro"))
b = pcbnew.LoadBoard(str(cb))
nets = {str(n) for n in b.GetNetsByName().keys() if str(n)}
out = {}


def go(name, text):
    d = w / name
    d.mkdir(exist_ok=True)
    (d / "c.dsn").write_text(text)
    W.fr(d / "c.dsn", d, cap)
    log = (d / "fr.log").read_text()
    m = re.search(r"started with (\d+) unrouted", log) or re.search(r"for (\d+) unrouted", log)
    out[name] = int(m.group(1)) if m else None
    print(name, out[name], flush=True)
    (w / "res.json").write_text(json.dumps(out))


raw = w / "raw.dsn"
pcbnew.ExportSpecctraDSN(b, str(raw))
t = raw.read_text()
go("00-raw-pcbnew", t)
kicad_py.run("export-dsn", cb, w / "cli.dsn")
t = (w / "cli.dsn").read_text()
go("01-raw-cli", t)
t, _ = keepout.strip_permissive_keepouts(t, keepout.permissive_zone_polygons(tree))
go("02-strip-permissive", t)
t, _ = keepout.power_layers_to_signal(t)
go("03-power-to-signal", t)
t = t.replace("(type route)", "(type protect)")
go("04-route-to-protect", t)
t = keepout.clamp_dsn(keepout.patch_dsn(t, keepout.netless_items(tree)), minima)
go("05-clamp-patch", t)
t = keepout.inflate_edge_keepouts(t, minima.get("min_copper_edge_clearance", 0))[0]
go("06-inflate-edge", t)
t = rules.apply_board_rules(t, tree, minima)[0]
go("07-board-rules", t)
t = re.sub(r'"([^"\n()]*/)"(\w+)""', r'"\1_\2_"', t)
go("08-netname-regex", t)
t, _ = W.R.keep_nets(t, nets)
go("09-keep-nets", t)
t, _ = snap_dsn(t, 10.0)
go("10-snap", t)
