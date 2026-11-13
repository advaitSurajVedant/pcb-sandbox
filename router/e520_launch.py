"""E520: karabas-nano ceiling job. Arms plain / dfr (designer copper of bundles #17 #0 #7 #18, fixed), seeds 0-2,
sequential (--jobs 1). Both arms use the v69 env (rings env; rings do not fire on karabas, so it equals v63).
Reuses e513_launch (env, flags, budget record); only the input board differs for dfr.
usage: tools/gpu-run e520-ceiling uv run python router/e520_launch.py [--dry]
Rows: runs/builder/e520/job/rows.jsonl. Gate (lead, per-seed mean): HEADROOM = dfr total opens over seeds 0-2 <=
plain total - 9 AND dfr opens on non-fixed nets <= plain's on those nets + 3; else NO-HEADROOM."""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e513_launch as E

OUT = ROOT / "runs/builder/e520/job"
DES = ROOT / "runs/builder/e520"
B = "karabas-nano_karabas-nano-revB"
ARMS = ("plain", "dfr")


def one(x):
    arm, bud, seed = x
    from router import e335_lay_search as e5
    a = e5.ap()
    src, inp = e5.board_paths(B)
    wd = OUT / "work" / ("s%d-%s" % (seed, arm))
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(DES / "designer-fixed.kicad_pcb" if arm == "dfr" else inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        s = DES / ("designer-fixed." + e) if arm == "dfr" else src / ("input." + e)
        if s.exists():
            shutil.copy(s, wd / ("input." + e))
    env = E.make_env("p8000", "rings")
    env["PCB_STAGES"] = "1"  # lead 11-12 15:05: stage snapshots per arm
    out = wd / "routed.kicad_pcb"
    argv = E.argv_of(wd, out, bud, seed)
    row = dict(exp="E520", board=B, arm=arm, budget_s=bud, seed=seed, load_start=list(os.getloadavg()))
    print("RUN", arm, seed, " ".join(argv), flush=True)
    t0 = time.time()
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(argv, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["route_s"] = round(time.time() - t0, 1)
    row["frac_budget"] = round(row["route_s"] / bud, 3)
    row["load_end"] = list(os.getloadavg())
    row.update(E.fr1(wd))
    if not out.exists():
        return dict(row, status="no_output")
    try:
        bare = wd / "bare.kicad_pcb"  # opens scored against the bare input board
        shutil.copy(inp, bare)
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
    print(json.dumps({k: row.get(k) for k in ("arm", "seed", "status", "opens", "frac_budget")}), flush=True)
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    bud = round(rec["pcbench__" + B]["route_s"])
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(arm, bud, sd) for sd in (0, 1, 2) for arm in ARMS]
    if a.dry:
        d = json.load(open(DES / "dsn_dry.json"))
        env = E.make_env("p8000", "rings")
        for arm, b, sd in jobs:
            print(arm, sd, "budget_s", b, {v: env.get(v) for v in E.ARM_VARS}, "fixed", d["dfr"]["type_fix"] if arm == "dfr" else 0)
        print("dfr input exists:", (DES / "designer-fixed.kicad_pcb").exists(), "dsn", d["dfr"], "locked", d["locked_in_board"])
        sys.exit(0)
    for j in jobs:
        one(j)
