"""E338 step 1: wire-by-wire lay. Arms D (default), W (wire by wire), WO (W inside the designer corridor). Lay alone.
Rows to runs/builder/e338/rows.jsonl."""
import argparse, collections, json, os, shutil, subprocess, time
from multiprocessing import Pool

from router import e335_lay_search as e5

ROOT = e5.ROOT
OUT = ROOT / "runs/builder/e338/step3"
ARMS = {"D": {}, "W": {"E338_LAY": "W"}, "WO": {"E338_LAY": "W", "E337_ORACLE": "O"},
        "DX": {"E338_EXACT": "1"}, "WX": {"E338_LAY": "W", "E338_EXACT": "1"},
        "RA": {"E338_REPLAY": "1", "E337_ORACLE": "L"}, "RX": {"E338_REPLAY": "1", "E337_ORACLE": "L", "E338_EXACT": "1"}}


def one(job):
    n, arm, cap = job
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(n)
    des = a._designer(ROOT, "pcbench__" + n) or a._designer(ROOT, n)
    wd = OUT / "work" / n / arm
    wd.mkdir(parents=True, exist_ok=True)
    for f_ in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru", "lay.json", "lay.kicad_pcb"):
        (wd / f_).unlink(missing_ok=True)   # E359: earlier runs leave read-only files
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, E318_SHORT="1", E337_DES=str(des), **ARMS[arm])
    row = dict(board=n, arm=arm)
    try:
        with open(wd / "lay.json", "w") as fo:
            subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(wd / "input.kicad_pcb"),
                            str(wd / "lay.kicad_pcb")], cwd=ROOT, env=env, stdout=fo, stderr=subprocess.DEVNULL, timeout=cap, check=True)
    except subprocess.TimeoutExpired:
        return dict(row, status="cap", secs=round(time.time() - t0, 1))
    except Exception as e:
        return dict(row, status="err:" + str(e)[:60], secs=round(time.time() - t0, 1))
    if arm in ("RA", "RX"):
        try:
            lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
            rp = [g["replay"] for g in lj["groups"] if "replay" in g]
            return dict(row, status="ok", secs=round(time.time() - t0, 1), groups=len(rp), wires=sum(x["wires"] for x in rp),
                        tot_mm=round(sum(x["tot_mm"] for x in rp), 1), pad_mm=round(sum(x["blocked_pad_mm"] for x in rp), 1),
                        edge_mm=round(sum(x["blocked_edge_mm"] for x in rp), 1), exact_mm=round(sum(x["exact_mm"] for x in rp), 1), sealed=sum(x["sealed"] for x in rp))
        except Exception as e:
            return dict(row, status="scoreerr:" + str(e)[:80])
    try:
        lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
        r = a.bundles_only(str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb"), str(des))
        nets = {x for b in r["list"] for x in b["nets"]}
        ob = a._segs_by_net(a.parse_board(wd / "lay.kicad_pcb"))
        db = a._segs_by_net(a.parse_board(des))
        laid = sum(e5.length(ob.get(x, [])) for x in nets)
        dl = sum(e5.length(db.get(x, [])) for x in nets)
        why = collections.Counter(g.get("why") for g in lj["groups"] if not g.get("laid"))
        row.update(status="ok", kept_mm=r["ours_mm"], designer_mm=r["designer_mm"], wires=lj["wires"], groups_laid=lj["laid"],
                   groups=len(lj["groups"]), laid_mm=round(laid, 1), des_mm=round(dl, 1), coverage=round(laid / dl, 3) if dl else None,
                   w_fol=sum(g.get("w_fol_mm", 0) for g in lj["groups"]), w_tot=sum(g.get("w_tot_mm", 0) for g in lj["groups"]), row_vias=sum(1 for l in lj["lanes"] if "via" in l), reasons=dict(lj.get("dbg_counts", {})), unlaid=dict(why),
                   secs=round(time.time() - t0, 1))
        try:
            o_ = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/e338_clr.py"), str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb")],
                                capture_output=True, text=True, timeout=120, cwd=ROOT)
            row["clr_errs"] = json.loads(o_.stdout.strip().splitlines()[-1])["errs"]
        except Exception as e:
            row["clr_errs"] = -1
    except Exception as e:
        row.update(status="scoreerr:" + str(e)[:80], secs=round(time.time() - t0, 1))
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--boards", default="")
    p.add_argument("--procs", type=int, default=16)
    p.add_argument("--cap", type=int, default=300)
    p.add_argument("--arms", default="D,W,DX,WX")
    o = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    boards = o.boards.split(",") if o.boards else e5.NAMED + [r[0] for r in json.load(open(e5.OUT / "train30.json"))]
    jobs = [(b, arm, o.cap) for b in boards for arm in o.arms.split(",")]
    with Pool(o.procs) as pl, open(OUT / "rows.jsonl", "a") as f:
        for row in pl.imap_unordered(one, jobs):
            f.write(json.dumps(row) + "\n")
            f.flush()
    print("done", len(jobs))


if __name__ == "__main__":
    main()
