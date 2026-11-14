"""E536 ceiling time split, one job, runs one after the other (--jobs 1): plain v70 vs v70 + PCB_CEIL_SPLIT=1.
Boards: Aleste seeds 0,1 and karabas-nano seed 0 (the flag must be inert there: budget 3674 < 8000). Both arms PCB_STAGES=1.
usage: tools/gpu-run e536-split uv run python router/e536_launch.py [--dry]
Rows: runs/builder/e536/job/rows.jsonl. Gate (lead): GAIN if arm Aleste opens summed over s0,s1 <= plain sum - 8 with shorts 0
and DRC not up; karabas arm within plain + 2; FLAT if within 7."""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "runs/builder/e536/job"
ARMS = {"plain": {}, "split": {"PCB_CEIL_SPLIT": "1"}}
JOBS = [("Aleste-520EX_aleste", 0), ("Aleste-520EX_aleste", 1), ("karabas-nano_karabas-nano-revB", 0)]
CAND = json.load(open(ROOT / "router/candidates/fr-keepout-v70.json"))["command"]   # v70 module and flags as scored


def mk_env(arm):
    env = dict(os.environ, PCB_STAGES="1")
    env.pop("PCB_CEIL_SPLIT", None)
    env.update(ARMS[arm])
    return env


def argv_of(inp, out, bud, seed):
    return [{"{input}": str(inp), "{output}": str(out), "{budget_s}": str(bud), "{seed}": str(seed)}.get(c, c) for c in CAND]


def one(x):
    arm, b, seed, bud = x
    from router import e335_lay_search as e5
    a = e5.ap()
    src, inp = e5.board_paths(b)
    wd = OUT / "work" / ("s%d-%s-%s" % (seed, arm, b[:8]))
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        s = src / ("input." + e)
        if s.exists():
            shutil.copy(s, wd / ("input." + e))
    env = mk_env(arm)
    out = wd / "routed.kicad_pcb"
    argv = argv_of(wd / "input.kicad_pcb", out, bud, seed)
    row = dict(exp="E536", board=b, arm=arm, budget_s=bud, seed=seed, env=ARMS[arm], load_start=list(os.getloadavg()))
    print("RUN", arm, b, seed, bud, "env", ARMS[arm], " ".join(argv), flush=True)
    t0 = time.time()
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(argv, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["route_s"] = round(time.time() - t0, 1)
    row["frac_budget"] = round(row["route_s"] / bud, 3)
    row["split_line"] = [ln for ln in (wd / "log.txt").read_text(errors="replace").splitlines() if ln.startswith("e536:")][:1]
    if not out.exists():
        return dict(row, status="no_output")
    try:
        bare = wd / "bare.kicad_pcb"
        shutil.copy(inp, bare)
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(bare), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    try:
        from eval import drc, metrics
        rep = drc.run(out, rules_from=wd / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        row.update(drc_errors=rep.get("errors"), drc_shorts=rep.get("shorts"))
    except Exception as e:
        row["drc_err"] = str(e)[:80]
    with open(OUT / "rows.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps({k: row.get(k) for k in ("board", "arm", "seed", "status", "opens", "frac_budget")}), flush=True)
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(arm, b, sd, round(rec["pcbench__" + b]["route_s"])) for b, sd in JOBS for arm in ARMS]
    if a.dry:
        for arm, b, sd, bud in jobs:
            print(arm, b, sd, bud, "env", ARMS[arm], "flag in run env:", mk_env(arm).get("PCB_CEIL_SPLIT"))
        print("argv:", " ".join(argv_of("IN", "OUT", 1, 0)))
        sys.exit(0)
    for j in jobs:
        one(j)
