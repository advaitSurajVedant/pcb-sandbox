"""E555: v71 (Referee command from its spec) with PCB_DRU_NECK=1 (on) vs unset (off) on ExG, pwm, mppt, srambo_1.
Per board the two arms run together, each pinned to 4 CPUs (disjoint cores); boards one after the other. Seed 0, full e14 budget.
usage: tools/gpu-run e555 uv run python router/e555_launch.py [--dry] [--boards exg,pwm,mppt,srambo]
Rows: runs/builder/e555/job/rows.jsonl; work dirs runs/builder/e555/job/work/<board>-<arm>/."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/e555/job"
SHORT = {"exg": "OpenHardwareExG_Shield_OpenHardwareExG_Shield", "pwm": "pwm-2420-lus_pwm-2420-lus",
         "mppt": "mppt-2420-hc_mppt-2420-hc", "srambo": "srambo_1_srambo_1"}
SPEC = ROOT / "runs/referee/pcb-nigxm/specs/fr-keepout-v71-e14-t1.json"
CPUS = {"off": [8, 9, 24, 25], "on": [10, 11, 26, 27]}


def src_of(b):
    hits = sorted(ROOT.glob("runs/eval/fr-keepout@v71-e14-*/dev-v2-rs2/pcbench__%s/s0/input.kicad_pcb" % b))
    assert hits, "no input for " + b
    return hits[0].parent


def spec_cmd(inp, out, bud, seed):
    cmd = json.load(open(SPEC))["command"]
    i, j = cmd.index("env"), cmd.index("uv")
    env = dict(a.split("=", 1) for a in cmd[i + 1:j])
    argv = [a.replace("{input}", str(inp)).replace("{output}", str(out)).replace("{budget_s}", str(bud)).replace("{seed}", str(seed))
            for a in cmd[j:]]
    return env, argv


def run(x):
    key, arm = x
    b = SHORT[key]
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    bud, seed = round(rec["pcbench__" + b]["route_s"]), 0
    src = src_of(b)
    wd = OUT / "work" / ("%s-%s" % (key, arm))
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(src / "input.kicad_pcb", wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    out = wd / "routed.kicad_pcb"
    xenv, argv = spec_cmd(wd / "input.kicad_pcb", out, bud, seed)
    env = dict(os.environ, **xenv)
    env.pop("PCB_DRU_NECK", None)
    if arm == "on":
        env["PCB_DRU_NECK"] = "1"
    row = dict(exp="E555", board=b, arm=arm, budget_s=bud, load_start=list(os.getloadavg()))
    t0 = time.time()
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(argv, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300,
                           preexec_fn=lambda: os.sched_setaffinity(0, CPUS[arm]))
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["route_s"] = round(time.time() - t0, 1)
    try:
        from router import e513_launch as E5
        row.update(E5.fr1(wd))
    except Exception:
        pass
    for ln in reversed((wd / "log.txt").read_text(errors="replace").splitlines()):
        if ln.startswith("{") and "total_s" in ln:
            (wd / "result.json").write_text(ln)
            try:
                j = json.loads(ln)
                row["dru_neck"] = j.get("dru_neck")
                row["legal_keys"] = {k: v for k, v in j.items() if "legal" in k.lower() or "delet" in k.lower()}
            except Exception:
                pass
            break
    if not out.exists():
        return dict(row, status="no_output")
    try:
        from router import e335_lay_search as e5
        a = e5.ap()
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    try:
        from eval import drc, metrics
        rep = drc.run(out, rules_from=wd / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        vs = [v for v in (rep["report"].get("violations") or []) if not drc._is_excluded(v)]
        types = {}
        for v in vs:
            types[v.get("type")] = types.get(v.get("type"), 0) + 1
        row.update(drc_errors=rep.get("errors"), drc_shorts=rep.get("shorts"), drc_types=types)
    except Exception as e:
        row["drc_err"] = str(e)[:80]
    with open(OUT / "rows.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--boards", default="exg,pwm,mppt,srambo")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.dry:
        for k in a.boards.split(","):
            print(k, spec_cmd("<in>", "<out>", 1, 0))
        sys.exit(0)
    for k in a.boards.split(","):
        print(k, "input from", src_of(SHORT[k]), flush=True)
    for k in a.boards.split(","):
        with Pool(2) as p:
            for r in p.imap_unordered(run, [(k, "off"), (k, "on")]):
                print(json.dumps({x: r.get(x) for x in ("board", "arm", "status", "opens", "route_s", "drc_shorts")}), flush=True)
