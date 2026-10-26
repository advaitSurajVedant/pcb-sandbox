"""E142 dry hand-off: usage e142_dry.py <board name> <seconds>. Plan -> DSN use_layer classes -> Freerouting -> SES -> board;
prints how many planned nets got a via or wire on the wrong layer, and the unrouted count. Needs system python3 (pcbnew) via eval.kicad_py."""
import json, subprocess, shutil, sys, re, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "scripts"))
from eval import kicad_py, sexpr
from eval.baselines import freerouting as base
from router.fr_keepout import keepout, e142_layers
import e142_plan

name, secs = sys.argv[1], int(sys.argv[2])
inp = Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
work = root / "runs/builder/e142" / ("dry-" + name)
work.mkdir(parents=True, exist_ok=True)
board = work / "board.kicad_pcb"
shutil.copyfile(inp, board)
for ext in (".kicad_pro", ".kicad_dru"):
    if inp.with_suffix(ext).exists():
        shutil.copyfile(inp.with_suffix(ext), board.with_suffix(ext))
plan, info = e142_plan.plan_nets(inp)
dsn, ses = work / "board.dsn", work / "board.ses"
kicad_py.run("export-dsn", board, dsn)
text = dsn.read_text()
minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
tree = sexpr.parse_file(inp)
items = keepout.netless_items(tree)
text, _ = keepout.strip_permissive_keepouts(text, keepout.permissive_zone_polygons(tree))
text, _ = keepout.power_layers_to_signal(text)
text = keepout.clamp_dsn(keepout.patch_dsn(text, items), minima)
text, _ = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))
text, st = e142_layers.apply(text, plan, no_via=len(sys.argv) > 3)
dsn.write_text(text)
cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(base.THREADS),
       f"--router.job_timeout={base._hms(secs)}"]
with open(work / "fr.log", "w") as log:
    try:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=secs + 60, cwd=work)
    except subprocess.TimeoutExpired:
        pass
sc = base._SCORE.findall((work / "fr.log").read_text(errors="replace"))
out = work / "routed.kicad_pcb"
if ses.exists() and ses.stat().st_size > 0:
    kicad_py.run("import-ses", board, ses, out)
res = {"planned_nets": len(plan), "split": st, "fr_score": sc[-1] if sc else None, "out": out.exists()}
if out.exists():
    A = e142_plan.A
    b = A.parse_board(out)
    nets = b["nets"]
    lay = b["layers"]
    inc = set()
    for m in re.finditer(r"\(class \S+_e142_\w([^(]*)", dsn.read_text()):
        inc |= {t.strip('"') for t in re.findall(r'"[^"]*"|[^\s"]+', m.group(1))}
    pl = {nets.index(n): l for n, l in plan.items() if n in nets and n in inc}
    res["enforced_nets"] = len(pl)
    wrong = sum(1 for t in b["tracks"] if t[6] in pl and lay[t[5]] != pl[t[6]])
    right = sum(1 for t in b["tracks"] if t[6] in pl and lay[t[5]] == pl[t[6]])
    pv = sum(1 for v in b["vias"] if v[4] in pl)
    res.update({"planned_tracks_on_layer": right, "planned_tracks_off_layer": wrong, "vias_on_planned_nets": pv,
                "vias_total": len(b["vias"])})
print(json.dumps(res, default=str)[:1500])
