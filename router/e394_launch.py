"""E394 step 2 launcher (for tools/gpu-run: no env prefix). Routes karabas-nano and Aleste once each, in parallel,
v62 settings (data/trunks-v62 default, PCB_E190=1 PCB_E329=1) + PCB_E394=1 + PCB_STAGES=1.
Rows: runs/builder/e394/s2/rows.jsonl; work: runs/builder/e394/s2/work/<board>."""
import json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e335_lay_search as e5  # noqa: E402

BOARDS = ["Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB"]
S2 = ROOT / "runs/builder/e394/s2"
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def job(b):
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    bud = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]["pcbench__" + b]["route_s"]
    wd = S2 / "work" / b
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", PCB_E394="1", PCB_STAGES="1")
    env.pop("E329_PLAN_DIR", None)
    row = dict(exp="E394s2", board=b, budget_s=bud)
    out = wd / "routed.kicad_pcb"
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(out), str(bud), "0"] + FLAGS,
                           cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        bd = a.bundles_only(str(wd / "input.kicad_pcb"), str(out), str(des))
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], kept_mm=bd["ours_mm"],
                   designer_mm=bd["designer_mm"], connections=r["connections"])
    except Exception as e:
        row.update(status="scoreerr:" + str(e)[:80])
    return row


if __name__ == "__main__":
    S2.mkdir(parents=True, exist_ok=True)
    with Pool(2) as p, open(S2 / "rows.jsonl", "a") as f:
        for r in p.imap_unordered(job, BOARDS):
            f.write(json.dumps(r) + "\n"); f.flush()
