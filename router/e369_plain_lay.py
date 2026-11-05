"""E369 plain-arm lay (input board only): the lay reads no designer board (E369_INPUT=1, E337_DES/ORACLE/REPLAY unset, a guard raises if set).
The designer board is opened only afterwards, to score (own side-by-side mm = bundles_only ours_mm).
  python3 router/e369_plain_lay.py test   [--boards a,b,c] [--k 4] [--cap s]  # local: V0 (K=1) vs best-of-K, rows in runs/builder/e369/plain/rows.jsonl
  python3 router/e369_plain_lay.py launch [--k 8] [--procs 6]                 # the 34 lay boards, V0 and best-of-K as separate jobs (for gpu-run)
Row: board, arm (V0|BOk), kept_mm, designer_mm, secs, pick, var_secs, own_sbs."""
import json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import plan_live  # noqa: E402
from router import e335_lay_search as e5  # noqa: E402

OUT = ROOT / "runs/builder/e369/plain"
TEST = ["Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v1", "kitspace_d20_tri_r0.2", "headstage-adapter_headstage_adapter"]


def lay_env(K, cap):
    env = {k: v for k, v in os.environ.items() if k not in plan_live.FORBIDDEN and not k.startswith(("PCB_PLAN_", "E369_"))}
    env.update(plan_live.arm_env()); env.update(E318_SHORT="1", E369_INPUT="1", E359_LAYCAP=str(cap))
    if K >= 2:
        env.update(PCB_PLAN_BEST_OF=str(K), PCB_PLAN_PICK="sbs", PCB_PLAN_KEEP="1")
    return env


def job(a):
    b, K, cap = a
    arm = "V0" if K < 2 else f"BO{K}"
    t0 = time.time()
    src, inp = e5.board_paths(b)
    wd = OUT / "work" / b / arm
    shutil.rmtree(wd, ignore_errors=True); wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    row = dict(board=b, arm=arm)
    try:
        with open(wd / "lay.json", "w") as fo:
            subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb")],
                           cwd=ROOT, env=lay_env(K, cap), stdout=fo, stderr=subprocess.PIPE, timeout=cap, check=True)
    except subprocess.TimeoutExpired:
        return dict(row, status="cap", secs=round(time.time() - t0, 1))
    except subprocess.CalledProcessError as e:
        return dict(row, status="err:" + (e.stderr or b"").decode()[-120:].replace("\n", " "), secs=round(time.time() - t0, 1))
    secs = round(time.time() - t0, 1)
    try:   # scoring only: the designer board is opened here, after the lay
        a_ = e5.ap()
        des = a_._designer(ROOT, "pcbench__" + b) or a_._designer(ROOT, b)
        lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
        r = a_.bundles_only(str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb"), str(des))
        pp = lj.get("plan_pick") or {}
        row.update(status="ok", kept_mm=r["ours_mm"], designer_mm=r["designer_mm"], secs=secs, wires=lj.get("wires"), groups_laid=lj.get("laid"),
                   pick=pp.get("pick"), var_secs=pp.get("secs"), own_sbs=pp.get("scores"))
    except Exception as e:
        row.update(status="scoreerr:" + str(e)[:80], secs=secs)
    return row


def run(jobs, procs, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(procs) as pl, open(rows, "a") as f:
        for r in pl.imap_unordered(job, jobs):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["board"][:30], r["arm"], r.get("status"), r.get("kept_mm"), r.get("secs"), flush=True)


def arg(n, d):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


if __name__ == "__main__":
    test = sys.argv[1:2] == ["test"]
    K = int(arg("--k", "4" if test else "8"))
    cap = int(arg("--cap", "7200"))
    OUT.mkdir(parents=True, exist_ok=True)
    if test:
        bs = arg("--boards", ",".join(TEST)).split(",")
        run([(b, k, cap) for b in bs for k in (1, K)], int(arg("--procs", "6")), OUT / "rows.jsonl")
    else:
        bs = sorted({json.loads(l)["board"] for l in open(ROOT / "runs/builder/e364/job34_resf/rows.jsonl") if l.strip()})
        big = ["Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB"]
        bs.sort(key=lambda b: (b not in big, b))
        run([(b, k, cap) for b in bs for k in (1, K)], int(arg("--procs", "6")), OUT / "rows34.jsonl")
