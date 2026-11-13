"""E524 s3 same-job test: v69 base (PCB_E513=1) vs base + PCB_MARGIN_TRIGGER=20; 6 boards x seeds 0-2, one job.
Each seed's 12 runs (6 boards x 2 arms) start together; seeds run one after the other.
usage: tools/gpu-run e524-s3 uv run python router/e524_launch.py [--dry]
Rows: runs/builder/e524/s3/rows.jsonl (opens, classes, vias, DRC, margin_trigger fields from the result JSON)."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e513_launch as E, e413_launch as L3

OUT = ROOT / "runs/builder/e524/s3"
BOARDS = {"exg": L3.SHORT["exg"], "p8000": E.BOARDS["p8000"], "logic": "74Logic_SA_ADC_SA-ADC", "mppt": L3.SHORT["mppt"],
          "think": E.BOARDS["think"], "hex": "4_digit_hex_display_4_digit_display"}
ARMS = {"base": {}, "trigger": {"PCB_MARGIN_TRIGGER": "20"}}


def make_env(arm):
    env = E.make_env("exg", "rings")   # v69: v63 env + scoped neck + PCB_E513 rings check
    env.pop("PCB_MARGIN_TRIGGER", None)
    env.update(ARMS[arm])
    return env


def job(x):
    key, arm, bud, seed = x
    from router import e335_lay_search as e5
    a = e5.ap()
    b = BOARDS[key]
    src, inp = e5.board_paths(b)
    wd = OUT / "work" / ("s%d-%s-%s" % (seed, arm, b))
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    out = wd / "routed.kicad_pcb"
    argv = E.argv_of(wd, out, bud, seed)
    row = dict(exp="E524", board=b, arm=arm, budget_s=bud, seed=seed, load_start=list(os.getloadavg()))
    t0 = time.time()
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(argv, cwd=ROOT, env=make_env(arm), stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    row["frac_budget"] = round(row["secs"] / bud, 3)
    row.update(E.fr1(wd))
    for ln in reversed((wd / "log.txt").read_text(errors="replace").splitlines()):   # result JSON: last line starting with {
        if ln.startswith("{") and "total_s" in ln:
            try:
                row["margin_trigger"] = json.loads(ln).get("margin_trigger")
            except Exception:
                pass
            break
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    try:
        from eval import drc, metrics
        rep = drc.run(out, rules_from=wd / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        row.update(drc_errors=rep.get("errors"), drc_shorts=rep.get("shorts"))
    except Exception as e:
        row["drc_err"] = str(e)[:80]
    return row


def run(x):
    r = job(x)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "rows.jsonl", "a") as f:
        f.write(json.dumps(r) + "\n")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--seeds", default="0,1,2")
    a = ap.parse_args()
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    for sd in [int(s) for s in a.seeds.split(",")]:
        jobs = [(k, arm, round(rec["pcbench__" + BOARDS[k]]["route_s"]), sd) for k in BOARDS for arm in ARMS]
        if a.dry:
            for k, arm, bud, s in jobs:
                e = make_env(arm)
                print(k, arm, bud, s, {v: e.get(v) for v in ("PCB_E513", "PCB_MARGIN_TRIGGER", "PCB_NECK_WALLED", "PCB_STAGES")})
            break
        with Pool(len(jobs)) as p:
            for r in p.imap_unordered(run, jobs, chunksize=1):
                print(json.dumps({k: r.get(k) for k in ("board", "arm", "seed", "status", "opens", "frac_budget")}), flush=True)
