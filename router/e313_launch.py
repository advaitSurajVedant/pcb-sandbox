"""E313: P8000, arm L = E308 B pipeline with ALL lanes the plan finds (--lane-ribbon all, copper off the board, hand-off fix),
arm C = Router v40 control: same flags/stages/budget/PCB_STAGES=1, no lanes. Both run at once (2 workers).
usage: e313_launch.py [--dry]   Out: runs/builder/e313/{L,C}/ (routed.kicad_pcb, stages/, run.json)."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e308_launch as e8  # noqa: E402

ROOT = e8.ROOT
BID, BUD = "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", 2178  # 6x eval budget (363 s), as E284's P8000 runs
e8.B["P8000"] = (BID, "all", BUD)


def cmd(arm):
    d = ROOT / "runs/builder/e313" / arm
    c = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(BUD), "0"] + e8.FLAGS
    if arm == "L":
        c += ["--lane-ribbon", "all", "--lane-keep"]
    return c, d


def main():
    arms = [x for x in sys.argv[1:] if x in ("L", "C")] or ["L", "C"]
    cs = {a: cmd(a) for a in arms}
    if "--dry" in sys.argv:
        for a, (c, _) in cs.items():
            print(a, ("E308_ARM=B " if a == "L" else "") + " ".join(c[4:]))
        return
    ps = {}
    for a, (c, d) in cs.items():
        d.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            s = e8.FR / BID / ("input" + ext)
            if s.exists():
                shutil.copy(s, d / ("input" + ext))
        env = dict(e8.ENV, E308_ARM="B") if a == "L" else dict(e8.ENV)
        ps[a] = (subprocess.Popen(c, cwd=ROOT, env=env, stdout=open(d / "log.json", "w"), stderr=open(d / "err.log", "w")), time.time(), d)
    for a, (p, t0, d) in ps.items():
        p.wait()
        r = dict(e8.finish("P8000", d, t0, p.returncode), arm=a)
        (d / "run.json").write_text(json.dumps(r))
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
