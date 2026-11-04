"""E335 step 1: run the bus lay ALONE (no Freerouting) in 8 variants per board; score the plan against the designer.

Variants: default; flip0..flip3 (the k-th largest group tries the other layer first); seed1..seed3 (shuffled group order).
One JSON row per (board, variant) appended to runs/builder/e335/rows.jsonl:
  board, variant, status, kept_mm (designer side-by-side mm kept: tools/autopsy.py bundles measure), designer_mm, wires,
  laid_mm (copper on bundle nets), des_mm (designer copper on same nets), coverage, secs.
Usage: python3 -m router.e335_lay_search [--boards a,b,..] [--procs 30] [--cap 600]
"""
import argparse, importlib.util, json, math, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/e335"
VARIANTS = ["default", "flip0", "flip1", "flip2", "flip3", "seed1", "seed2", "seed3"]
NAMED = ["kitspace_Control_20Board", "srambo_1_srambo_1", "karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]
_ap = None


def ap():
    global _ap
    if _ap is None:
        spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
        _ap = importlib.util.module_from_spec(spec)
        sys.modules["autopsy"] = _ap
        spec.loader.exec_module(_ap)
    return _ap


def board_paths(n):
    dev = ROOT / "runs/structure-freeze/dev-v2-rs2" / ("pcbench__" + n)
    if (dev / "input.kicad_pcb").exists():
        return dev, dev / "input.kicad_pcb"
    d = Path.home() / "pcb-data/pcbench" / n
    return d, d / "unrouted.kicad_pcb"


def length(ss):
    return sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in ss)


def one(job):
    n, var, cap = job
    t0 = time.time()
    a = ap()
    src, inp = board_paths(n)
    wd = OUT / "work" / n / var
    wd.mkdir(parents=True, exist_ok=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, E318_SHORT="1")
    if var.startswith("flip"):
        env["E335_FLIP"] = var[4:]
    if var.startswith("seed"):
        env["E335_SEED"] = var[4:]
    row = dict(board=n, variant=var)
    try:
        with open(wd / "lay.json", "w") as fo:
            subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(wd / "input.kicad_pcb"),
                            str(wd / "lay.kicad_pcb")], cwd=ROOT, env=env, stdout=fo, stderr=subprocess.DEVNULL, timeout=cap, check=True)
    except subprocess.TimeoutExpired:
        row.update(status="cap", secs=round(time.time() - t0, 1))
        return row
    except Exception as e:
        row.update(status="err:" + str(e)[:60], secs=round(time.time() - t0, 1))
        return row
    try:
        lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
        des = a._designer(ROOT, "pcbench__" + n) or a._designer(ROOT, n)
        r = a.bundles_only(str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb"), str(des))
        nets = {x for b in r["list"] for x in b["nets"]}
        ob = a._segs_by_net(a.parse_board(wd / "lay.kicad_pcb"))
        db = a._segs_by_net(a.parse_board(des))
        laid = sum(length(ob.get(x, [])) for x in nets)
        dl = sum(length(db.get(x, [])) for x in nets)
        row.update(status="ok", kept_mm=r["ours_mm"], designer_mm=r["designer_mm"], bundles=r["bundles"], wires=lj["wires"],
                   groups_laid=lj["laid"], laid_mm=round(laid, 1), des_mm=round(dl, 1), coverage=round(laid / dl, 3) if dl else None,
                   secs=round(time.time() - t0, 1))
    except Exception as e:
        row.update(status="scoreerr:" + str(e)[:80], secs=round(time.time() - t0, 1))
    return row


def main():
    ap_ = argparse.ArgumentParser()
    ap_.add_argument("--boards", default="")
    ap_.add_argument("--procs", type=int, default=30)
    ap_.add_argument("--cap", type=int, default=600)
    ap_.add_argument("--variants", default=",".join(VARIANTS))
    o = ap_.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    boards = o.boards.split(",") if o.boards else NAMED + [r[0] for r in json.load(open(OUT / "train30.json"))]
    jobs = [(b, v, o.cap) for b in boards for v in o.variants.split(",")]
    with Pool(o.procs) as p, open(OUT / "rows.jsonl", "a") as f:
        for row in p.imap_unordered(one, jobs):
            f.write(json.dumps(row) + "\n")
            f.flush()
    print("done", len(jobs))


if __name__ == "__main__":
    main()
