"""Plan-first core, full-route launcher (E209 step 4): input board -> plan (router/core/plan.py) -> ribbons laid LOCKED
(router/core/ribbons.py; KiCad's DSN export writes locked copper as type fix, so Freerouting cannot move it) -> Router v40
(python -m router.fr_keepout, its flags, PCB_E190 finishing, PCB_STAGES=1) routes the single wires with the ribbons in place
-> output board. Stage snapshots land in <out dir>/stages/ (v40's own, plus 00-ribbons beside them).
usage: python router/core/launch.py --board <dev-v2 board id, e.g. pcbench__karabas-nano_karabas-nano-revB> [--suite dev-v2-rs2]
           [--budget S] [--out DIR] [--no-lock]
Default input: runs/structure-freeze/<suite>/<board>/input.kicad_pcb (+ .kicad_pro/.kicad_dru); budget = e14's 6 s x required
connections time (as E200's launcher) unless --budget.
Karabas full route: tools/gpu-run e209karabas uv run python router/core/launch.py --board pcbench__karabas-nano_karabas-nano-revB
Output: <out>/routed.kicad_pcb, <out>/launch.json (last stdout line)."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def main():
    bid = arg("--board")
    suite = arg("--suite", "dev-v2-rs2")
    src = ROOT / "runs/structure-freeze" / suite / bid
    out = Path(arg("--out", str(ROOT / "runs/builder/e209/launch" / bid)))
    out.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / ("input" + ext)).exists():
            shutil.copyfile(src / ("input" + ext), out / ("plain_input" + ext))
            shutil.copyfile(src / ("input" + ext), out / ("input" + ext))
    res = dict(board=bid, out=str(out))
    t0 = time.time()
    from router.core.plan import plan_board
    pr = plan_board(out / "plain_input.kicad_pcb", out / "plan", None, png=False)
    res["plan"] = dict(bundles=len(pr["bundles"]), stats=pr["stats"], s=round(time.time() - t0, 1))
    r = sh(["/usr/bin/python3", "router/core/ribbons.py", str(out / "plain_input.kicad_pcb"), str(out / "plan/plan.json"),
            str(out / "input.kicad_pcb"), str(out / "ribbons.json")] + ([] if "--no-lock" in sys.argv else ["--lock"]))
    if r.returncode:
        res["error"] = "ribbons: " + r.stderr[-300:]
        print(json.dumps(res))
        sys.exit(1)
    res["ribbons"] = json.loads(r.stdout.strip().splitlines()[-1])
    for ext in (".kicad_pro", ".kicad_dru"):   # ribbons.py copies the rules beside its output; keep the scorer's own
        if (src / ("input" + ext)).exists():
            shutil.copyfile(src / ("input" + ext), out / ("input" + ext))
    b = arg("--budget")
    if b is None:
        from eval import budget
        b = min(14400.0, max(600.0, 6.0 * budget.for_board(suite, bid)["required"]))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e209")
    t1 = time.time()
    with open(out / "log.json", "w") as lo, open(out / "err.log", "w") as er:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"),
                            str(int(float(b))), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res.update(budget_s=int(float(b)), route_s=round(time.time() - t1, 1), exit=p.returncode,
               routed=(out / "routed.kicad_pcb").exists())
    if res["routed"]:
        d = sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out / "drc.json"),
                str(out / "routed.kicad_pcb")], timeout=900)
        try:
            from collections import Counter
            c = Counter(v["type"] for v in json.loads((out / "drc.json").read_text())["violations"])
            res["drc_types"] = dict(c)
        except Exception as e:  # noqa: BLE001
            res["drc_error"] = repr(e)[:120] + d.stderr[-100:]
    (out / "launch.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
