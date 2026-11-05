"""E365 step 3 + E369 step 4 launcher (fixed args, for tools/gpu-run: no env prefix, so the env is set here).
One pool of 6 procs, the 6 full-route jobs first (Aleste, karabas x var default/best/worst kept_mm of runs/builder/e365/rows.jsonl),
then the best-of-8 lay (PCB_PLAN_BEST_OF=8 PCB_PLAN_PICK=sbs PCB_PLAN_KEEP=1, arm RESF) on the 34 lay boards of e364.
Rows: runs/builder/e365/s2/rows.jsonl (routes), runs/builder/e369/s4/rows.jsonl (lays). Work: runs/builder/e365/s2/work, e369/s4/work."""
import json
import os
import shutil
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e360_lay  # noqa: E402,F401  (defines arm RESF)
from router import e338_lay_search as m  # noqa: E402
from router import e335_lay_search as e5  # noqa: E402

BOARDS = ["Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB"]
S2 = ROOT / "runs/builder/e365/s2"
S4 = ROOT / "runs/builder/e369/s4"
LAY_CAP = 7200
m.ARMS["BO8"] = dict(m.ARMS["RESF"], E364_POPSCALE="8000", E348_LOG="1", PCB_PLAN_BEST_OF="8", PCB_PLAN_PICK="sbs", PCB_PLAN_KEEP="1")
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def variants():
    """board -> {default: 0, best: var, worst: var} by kept_mm among status ok rows of the E365 step 1."""
    rows = [json.loads(l) for l in open(ROOT / "runs/builder/e365/rows.jsonl") if l.strip()]
    out = {}
    for b in BOARDS:
        ok = [r for r in rows if r["board"] == b and r.get("status") == "ok"]
        out[b] = {"default": 0, "best": max(ok, key=lambda r: r["kept_mm"])["var"], "worst": min(ok, key=lambda r: r["kept_mm"])["var"]}
    return out


def route_job(job):
    b, name, var = job
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    bud = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]["pcbench__" + b]["route_s"]
    wd = S2 / "work" / b / name
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), E365_VAR=str(var))
    for k in ("PCB_PLAN_BEST_OF", "PCB_PLAN_PICK", "PCB_PLAN_KEEP"):
        env.pop(k, None)
    row = dict(exp="E365s3", board=b, arm=name, var=var, budget_s=bud)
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
    try:   # shorts + DRC errors by KiCad's own check, best effort
        rep = wd / "drc.json"
        subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "-o", str(rep), str(out)],
                       cwd=ROOT, capture_output=True, timeout=600)
        v = json.load(open(rep)).get("violations", [])
        row["drc_errors"] = len(v)
        row["shorts"] = sum(1 for x in v if x.get("type") == "shorting_items")
    except Exception as e:
        row["drc_errors"] = None
        row["drc_err"] = str(e)[:60]
    return row


def lay_job(b):
    m.OUT = S4 / "work"
    r = m.one((b, "BO8", LAY_CAP))
    wd = m.OUT / "work" / b / "BO8"
    r["exp"] = "E369s4"
    try:
        a = e5.ap()
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
        pp = lj.get("plan_pick", {})
        v0 = wd / "lay.kicad_pcb.v0"
        bd0 = a.bundles_only(str(wd / "input.kicad_pcb"), str(v0), str(des))
        r.update(v0_kept_mm=bd0["ours_mm"], pick=pp.get("pick"), pick_kept_mm=r.get("kept_mm"), sum_lay_s=round(sum(pp.get("secs", [])), 1),
                 v0_s=(pp.get("secs") or [None])[0], var_secs=pp.get("secs"), own_sbs=pp.get("scores"))
    except Exception as e:
        r["s4_err"] = str(e)[:80]
    return r


def main():
    S2.mkdir(parents=True, exist_ok=True)
    S4.mkdir(parents=True, exist_ok=True)
    vs = variants()
    rjobs = [(b, n, v) for b in BOARDS for n, v in vs[b].items()]
    boards34 = sorted({json.loads(l)["board"] for l in open(ROOT / "runs/builder/e364/job34_resf/rows.jsonl") if l.strip()})
    boards34.sort(key=lambda b: (b not in BOARDS, b))   # big boards first
    print("variants", vs, "lay boards", len(boards34), flush=True)
    with Pool(6) as pl, open(S2 / "rows.jsonl", "a") as f2, open(S4 / "rows.jsonl", "a") as f4:
        res = [(pl.apply_async(route_job, (j,)), f2) for j in rjobs] + [(pl.apply_async(lay_job, (b,)), f4) for b in boards34]
        for ar, f in res:
            f.write(json.dumps(ar.get()) + "\n")
            f.flush()
    print("done", len(res), flush=True)


if __name__ == "__main__":
    main()
