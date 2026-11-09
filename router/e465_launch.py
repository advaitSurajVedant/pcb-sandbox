"""E465 step 3: karabas-nano, plain v63 vs v63 + the full-length ribbon store (data/trunks-e465), same job.
usage: tools/gpu-run e465 uv run python scripts/e465_launch.py [--frac 1.0] [--tag s3] [--dry]
Arms: plain (E329_PLAN_DIR=data/trunks, as v63); e465 (E329_PLAN_DIR=data/trunks-e465, E329_TRUNK_TYPE=fix = ribbons kept as fixed wires
through Freerouting pass 1). The group layer hop (via rows) is NOT in the router: E463 stopped at step 1, and E383's via rows are the
only via-row code (router/fr_keepout/via_row.py, PCB_E383). This arm has no vias in the store. Rows: runs/builder/e465/<tag>/rows.jsonl
(opens, classes, vias, plus side-by-side mm via tools/autopsy bundles_only for the 5 sets). Exit 1 unless all arms have status ok."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e429_launch as L9

B = "karabas-nano_karabas-nano-revB"
ARMS = ("plain", "e465")
SETS = {("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")}


def sbs(a, out, inp, des):
    r = a.bundles_only(str(inp), str(out), str(des))
    seen = {}
    for x in r["list"]:
        k = (x["a"], x["b"])
        if k in SETS and k not in seen:
            seen[k] = x["ours_mm"]
    return {"%s-%s" % k: v for k, v in seen.items()}


def job(x):
    arm, bud, tag, seed = x
    from router import e335_lay_search as e5
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(B)
    wd = ROOT / "runs/builder/e465" / tag / "work" / arm
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1")
    for k in ("PCB_POUR_GUARD", "E432_FLOOR", "PCB_E464", "E329_TRUNK_TYPE", "E322_TRUNKS"):
        env.pop(k, None)
    if arm == "e465":  # s7: E322_TRUNKS (explicit plan file) makes trunk_fix merge put the ribbons back after import
        env.update(E329_PLAN_DIR=str(ROOT / "data/trunks-e465"), E329_TRUNK_TYPE="fix", E322_TRUNKS=str(ROOT / "data/trunks-e465/karabas.json"))
    row = dict(exp="E465", board=B, arm=arm, budget_s=bud, tag=tag)
    out = wd / "routed.kicad_pcb"
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(out), str(bud), str(seed)] + L9.FLAGS,
                           cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + B) or a._designer(ROOT, B)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
        row["sbs_final"] = sbs(a, out, wd / "input.kicad_pcb", des)
        st = wd / "stages"
        if st.exists():  # side by side after pass 1 = the first routed snapshot after the trunk stage
            tr = [json.loads(l) for l in (st / "trace.jsonl").read_text().splitlines() if l.strip()]
            row["stages"] = [t["stage"] for t in tr]
            p1 = [t for t in tr if t["stage"] == "import"]  # "import" = board after Freerouting pass 1 is read back, before legalize/retries
            if p1:
                row["pass1_file"] = p1[0]["file"]
                row["pass1_t_s"] = p1[0]["t_s"]
                row["sbs_pass1"] = sbs(a, st / p1[0]["file"], wd / "input.kicad_pcb", des)
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--tag", default="s4")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    bud = round(a.frac * rec["pcbench__" + B]["route_s"])
    jobs = [(arm, bud, a.tag, 0) for arm in ARMS]
    if a.dry:
        print(len(jobs), "board jobs, 3 in parallel")
        for j in jobs:
            print(j[0], B, "budget_s", j[1], "env", ("E329_PLAN_DIR=data/trunks-e465 E329_TRUNK_TYPE=" + "fix E322_TRUNKS=data/trunks-e465/karabas.json") if j[0] != "plain" else "v63 (data/trunks)")
        store = sorted((ROOT / "data/trunks-e465").glob("*.json"))
        print("store files", [f.name for f in store])
        print("pass-1 snapshot per arm: runs/builder/e465/%s/work/<arm>/stages/NN-import.kicad_pcb (trace.jsonl stage import); rows hold sbs_pass1" % a.tag)
        print("rows ->", ROOT / "runs/builder/e465" / a.tag / "rows.jsonl")
        sys.exit(0)
    d = ROOT / "runs/builder/e465" / a.tag
    d.mkdir(parents=True, exist_ok=True)
    bad = 0
    with Pool(3) as p, open(d / "rows.jsonl", "a") as f:
        for r in p.imap_unordered(job, jobs, chunksize=1):
            f.write(json.dumps(r) + "\n"); f.flush()
            bad += r.get("status") != "ok"
    sys.exit(1 if bad else 0)
