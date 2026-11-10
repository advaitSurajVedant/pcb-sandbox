"""E375 v62: Aleste + karabas-nano, PCB_E329=1, plan dir = the committed default data/trunks-v62 (no plan-dir env). Informational.
usage: tools/gpu-run e375v62 uv run python router/e375_v62_run.py <outdir> [budget_s]   (default: e14 plan = min(14400, max(600, 6 x required)))
Writes <outdir>/<short>/{routed.kicad_pcb, stages/, run.json, bundles.txt, autopsy.json}."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
out0 = Path(sys.argv[1])
out0 = out0 if out0.is_absolute() else ROOT / out0
BUD = sys.argv[2] if len(sys.argv) > 2 else None
R = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"aleste": "pcbench__Aleste-520EX_aleste", "karabas": "pcbench__karabas-nano_karabas-nano-revB"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def budget(bid):
    if BUD:
        return BUD
    from eval import budget as B
    return str(int(min(14400.0, max(600.0, 6.0 * B.for_board("dev-v2-rs2", bid)["required"]))))


def one(item):
    short, full = item
    out = out0 / short
    out.mkdir(parents=True, exist_ok=True)
    for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (R / full / ("input" + e)).exists():
            shutil.copy(R / full / ("input" + e), out / ("input" + e))
    env = dict(os.environ, PCB_STAGES="1", PCB_E190="1", PCB_WITH_RULES="1", PCB_E329="1")
    for k in ("E329_PLAN_DIR", "E322_TRUNKS", "PCB_E369_K"):
        env.pop(k, None)
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"),
           budget(full), "0"] + FLAGS
    t0 = __import__("time").time()
    with open(out / "log.json", "w") as lo, open(out / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res = {"rc": p.returncode, "seconds": round(__import__("time").time() - t0)}
    if (out / "routed.kicad_pcb").exists():
        a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(out / "routed.kicad_pcb"), "--input",
                            str(out / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
        (out / "autopsy.json").write_text(a.stdout)
        try:
            res["autopsy"] = json.JSONDecoder().raw_decode(a.stdout)[0]
        except Exception:
            res["autopsy"] = a.stdout[-300:]
        b = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(out / "input.kicad_pcb"), "--routed",
                            str(out / "routed.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
        (out / "bundles.txt").write_text(b.stdout)
    (out / "run.json").write_text(json.dumps(res)[:20000])


with ThreadPoolExecutor(2) as ex:
    list(ex.map(one, BOARDS.items()))
