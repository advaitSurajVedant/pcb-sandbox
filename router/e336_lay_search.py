"""E336 step 1: lay ALONE with run-length options, whole board and per longest bundle; rows to runs/builder/e336/rows.jsonl.
Options: default | ext_block | ext_pins | split | ext_pins_split ; scope: all | g0..g3 (k-th largest group only)."""
import argparse, json, os, shutil, subprocess, time
from multiprocessing import Pool

from router import e335_lay_search as e5

ROOT = e5.ROOT
OUT = ROOT / "runs/builder/e336"
OPTS = {"default": {}, "ext_block": {"E336_EXT": "block"}, "ext_pins": {"E336_EXT": "pins"},
        "split": {"E336_SPLIT": "1"}, "ext_pins_split": {"E336_EXT": "pins", "E336_SPLIT": "1"}}


def one(job):
    n, opt, scope, cap = job
    var = opt + "_" + scope
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(n)
    wd = OUT / "work" / n / var
    wd.mkdir(parents=True, exist_ok=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, E318_SHORT="1", **OPTS[opt])
    if scope != "all":
        env["E336_ONLY"] = scope[1:]
    row = dict(board=n, opt=opt, scope=scope)
    try:
        with open(wd / "lay.json", "w") as fo:
            subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(wd / "input.kicad_pcb"),
                            str(wd / "lay.kicad_pcb")], cwd=ROOT, env=env, stdout=fo, stderr=subprocess.DEVNULL, timeout=cap, check=True)
    except subprocess.TimeoutExpired:
        return dict(row, status="cap", secs=round(time.time() - t0, 1))
    except Exception as e:
        return dict(row, status="err:" + str(e)[:60], secs=round(time.time() - t0, 1))
    try:
        lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
        des = a._designer(ROOT, "pcbench__" + n) or a._designer(ROOT, n)
        r = a.bundles_only(str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb"), str(des))
        nets = {x for b in r["list"] for x in b["nets"]}
        ob = a._segs_by_net(a.parse_board(wd / "lay.kicad_pcb"))
        db = a._segs_by_net(a.parse_board(des))
        laid = sum(e5.length(ob.get(x, [])) for x in nets)
        dl = sum(e5.length(db.get(x, [])) for x in nets)
        row.update(status="ok", kept_mm=r["ours_mm"], designer_mm=r["designer_mm"], wires=lj["wires"], groups_laid=lj["laid"],
                   laid_mm=round(laid, 1), des_mm=round(dl, 1), coverage=round(laid / dl, 3) if dl else None,
                   row_vias=sum(1 for l in lj["lanes"] if "via" in l), secs=round(time.time() - t0, 1))
    except Exception as e:
        row.update(status="scoreerr:" + str(e)[:80], secs=round(time.time() - t0, 1))
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--boards", default="")
    p.add_argument("--procs", type=int, default=16)
    p.add_argument("--cap", type=int, default=300)
    p.add_argument("--opts", default=",".join(OPTS))
    p.add_argument("--scopes", default="all,g0,g1,g2,g3")
    o = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    boards = o.boards.split(",") if o.boards else e5.NAMED + [r[0] for r in json.load(open(e5.OUT / "train30.json"))]
    jobs = [(b, op, sc, o.cap) for b in boards for op in o.opts.split(",") for sc in o.scopes.split(",")
            if not (op == "default" and sc != "all")]
    with Pool(o.procs) as pl, open(OUT / "rows.jsonl", "a") as f:
        for row in pl.imap_unordered(one, jobs):
            f.write(json.dumps(row) + "\n")
            f.flush()
    print("done", len(jobs))


if __name__ == "__main__":
    main()
