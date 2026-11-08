"""E428 launcher: v63 (arm off) and v63 + block-first (PCB_E428=1, arm on) on the same boards at the same budget, all jobs in parallel.
usage: python router/e428_launch.py --boards 120-ch.. --frac 0.27 [--arms off,on] [--tag s1]   (budget = frac * the v63 budget of the board; --budget S overrides)
For tools/gpu-run use: tools/gpu-run e428 uv run python router/e428_launch.py --boards ... Rows: runs/builder/e428/<tag>/rows.jsonl; work: .../work/<board>-<arm>.
Needs data/blocks/<sha1 of the input>.json (python3 scripts/e428_split.py <input>) for the arm on."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SHORT = {"120": "kitspace_120-channel-test-board", "aleste": "Aleste-520EX_aleste", "karabas": "karabas-nano_karabas-nano-revB",
         "pslab": "kitspace_PSLab", "p8000": "P8000_WDC_Emulator_P8000_WDC_Emulator"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
A = None


def job(x):
    b, arm, bud, tag = x
    from router import e335_lay_search as e5
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    wd = ROOT / "runs/builder/e428" / tag / "work" / f"{b}-{arm}"
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1")
    if arm == "on":
        env["PCB_E428"] = "1"
    row = dict(exp="E428", board=b, arm=arm, budget_s=bud)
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
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
        bd = a.bundles_only(str(wd / "input.kicad_pcb"), str(out), str(des))
        row.update(kept_mm=bd["ours_mm"], designer_mm=bd["designer_mm"])
    except Exception as e:
        row.setdefault("status", "scoreerr:" + str(e)[:80])
    try:
        info = {}
        for ln in (wd / "log.txt").read_text(errors="replace").splitlines():
            if ln.startswith('{"router"'):
                info = json.loads(ln)   # the router prints its info as one JSON line in the log; there is no routed.json
        row["block_first"] = info.get("block_first")
    except Exception:
        pass
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--boards", default="120", help="comma list of: " + ",".join(SHORT))
    ap.add_argument("--frac", type=float, default=0.27)
    ap.add_argument("--budget", type=float, default=0)
    ap.add_argument("--arms", default="off,on")
    ap.add_argument("--tag", default="s1")
    a = ap.parse_args()
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    jobs = []
    for k in a.boards.split(","):
        b = SHORT[k]
        bud = a.budget or round(a.frac * rec["pcbench__" + b]["route_s"])
        jobs += [(b, arm, bud, a.tag) for arm in a.arms.split(",")]
    d = ROOT / "runs/builder/e428" / a.tag
    d.mkdir(parents=True, exist_ok=True)
    with Pool(len(jobs)) as p, open(d / "rows.jsonl", "a") as f:
        for r in p.imap_unordered(job, jobs):
            f.write(json.dumps(r) + "\n"); f.flush()
