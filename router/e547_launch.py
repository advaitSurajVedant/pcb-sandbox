"""E547: karabas-nano only, two arms in parallel (--jobs 2): PLAIN = v71 as the Referee ran it (runs/referee/pcb-nigxm specs
fr-keepout-v71-e14-t1: same module, flags, env PCB_STAGES=1 PCB_FIN_STATIC=1 PCB_E190=1 PCB_E329=1 E329_PLAN_DIR, budget 3714 s,
seed 0); LOCKED = the same command on runs/builder/e547/locked.kicad_pcb (designer copper of 12 nets, locked). The only difference
between the arms is the input board file (--arm). Each arm is pinned to 4 of the Referee's 8 CPUs (disjoint physical cores).
usage: tools/gpu-run e547-karabas uv run python router/e547_launch.py [--dry]    (nothing else may run beside it)
Rows: runs/builder/e547/job/rows.jsonl; per arm work dir runs/builder/e547/job/work/<arm>/."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/e547/job"
E = ROOT / "runs/builder/e547"
B = "karabas-nano_karabas-nano-revB"
SPEC = ROOT / "runs/referee/pcb-nigxm/specs/fr-keepout-v71-e14-t1.json"
SRC = ROOT / "runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
CPUS = {"plain": [8, 9, 24, 25], "locked": [10, 11, 26, 27]}  # Referee set 8-11,24-27 split by core pair
ARMS = ("plain", "locked")


def spec_cmd(inp, out, bud, seed):
    """The spec's command with its env prefix and the cpu_wrap removed (affinity set by the launcher); returns (env_extra, argv)."""
    cmd = json.load(open(SPEC))["command"]
    i = cmd.index("env")
    j = cmd.index("uv")
    env = dict(a.split("=", 1) for a in cmd[i + 1:j])
    argv = [a.replace("{input}", str(inp)).replace("{output}", str(out)).replace("{budget_s}", str(bud)).replace("{seed}", str(seed))
            for a in cmd[j:]]
    return env, argv


def budget():
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    return round(rec["pcbench__" + B]["route_s"])


def run(arm):
    from router import e335_lay_search as e5
    from router import e513_launch as E5
    bud, seed = budget(), 0
    wd = OUT / "work" / arm
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(E / "locked.kicad_pcb" if arm == "locked" else SRC / "input.kicad_pcb", wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        shutil.copy(SRC / ("input." + e), wd / ("input." + e))
    out = wd / "routed.kicad_pcb"
    xenv, argv = spec_cmd(wd / "input.kicad_pcb", out, bud, seed)
    env = dict(os.environ, **xenv)
    row = dict(exp="E547", board=B, arm=arm, budget_s=bud, seed=seed, cpus=CPUS[arm], load_start=list(os.getloadavg()))
    t0 = time.time()
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(argv, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300,
                           preexec_fn=lambda: os.sched_setaffinity(0, CPUS[arm]))
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["route_s"] = round(time.time() - t0, 1)
    row["frac_budget"] = round(row["route_s"] / bud, 3)
    row.update(E5.fr1(wd))
    if not out.exists():
        return dict(row, status="no_output")
    try:
        a = e5.ap()
        bare = wd / "bare.kicad_pcb"  # opens scored against the bare input board
        shutil.copy(SRC / "input.kicad_pcb", bare)
        des = a._designer(ROOT, "pcbench__" + B) or a._designer(ROOT, B)
        r = a.autopsy(str(out), str(bare), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    try:
        from eval import drc, metrics
        rep = drc.run(out, rules_from=wd / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        vs = [v for v in (rep["report"].get("violations") or []) if not drc._is_excluded(v)]
        row.update(drc_errors=rep.get("errors"), drc_shorts=rep.get("shorts"), mask_bridge=sum(v.get("type") == "solder_mask_bridge" for v in vs))
    except Exception as e:
        row["drc_err"] = str(e)[:80]
    with open(OUT / "rows.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--arm", choices=ARMS, help="run one arm only (default both, in parallel)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.dry:
        for arm in ARMS:
            env, argv = spec_cmd("<%s>/input.kicad_pcb" % arm, "<%s>/routed.kicad_pcb" % arm, budget(), 0)
            print(arm, "cpus", CPUS[arm], "env", env, "argv", " ".join(argv))
        sys.exit(0)
    arms = (a.arm,) if a.arm else ARMS
    with Pool(len(arms)) as p:
        for r in p.imap_unordered(run, arms):
            print(json.dumps({k: r.get(k) for k in ("arm", "status", "opens", "classes", "frac_budget", "drc_shorts")}), flush=True)
