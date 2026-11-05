"""E372 launcher: lay the 8 E369 plain-rule bus-plan variants on TRAINING boards (~/pcb-data/pcbench minus the dev-v2 boards; never holdout)
and write one row per board x variant x group (features and label as router/learn/e371_group_table.py), plus one 'board' row with the
designer's side-by-side mm (tools/autopsy.py bundles measure). The lay reads only the stripped input (unrouted.kicad_pcb); the designer
board (runs/fixtures/<b>/raw.kicad_pcb) is opened after the lay, to score only.
  uv run python router/e372_train_lay.py list  [--max-pads 350]            # write the eligible-board list (boards.txt)
  uv run python router/e372_train_lay.py run   [--boards a,b] [--limit N] [--procs 8] [--cap 1500] [--v0-cap 120]
Per board: a V0 pass first (cap --v0-cap s; slower boards are skipped as 'slow'), then the best-of-8 lay (all 8 variants kept).
Resume: boards already in rows.jsonl (any status) are skipped. Full stderr of every lay: OUT/work/<b>/<arm>/stderr.txt.
Rows: out dir runs/builder/e372/ (rows.jsonl: group rows {board,var,g,...,kept}; boards.jsonl: {board,status,secs,v0_secs,designer_mm,...})."""
import argparse, json, os, re, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/e372"
PCB = Path.home() / "pcb-data/pcbench"
DEV = ROOT / "runs/structure-freeze/dev-v2-rs2"
FIX = ROOT / "runs/fixtures"


def train_boards():
    dev = {p.name[len("pcbench__"):] for p in DEV.iterdir() if p.name.startswith("pcbench__")}
    return sorted(p.name for p in PCB.iterdir() if p.is_dir() and p.name not in dev and (p / "unrouted.kicad_pcb").exists())


def npads(b):
    return len(re.findall(r"\(pad ", (PCB / b / "unrouted.kicad_pcb").read_text(errors="replace")))


def has_designer_copper(b):
    f = FIX / b / "raw.kicad_pcb"
    if not f.exists():
        return False
    t = f.read_text(errors="replace")
    return len(re.findall(r"\(segment ", t)) >= 10


def lay(b, K, cap, wd):
    from router.fr_keepout import plan_live
    import router.e369_plain_lay as pl
    env = pl.lay_env(K, cap)
    wd.mkdir(parents=True, exist_ok=True)
    shutil.copy(PCB / b / "unrouted.kicad_pcb", wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (PCB / b / ("input." + e)).exists():
            shutil.copy(PCB / b / ("input." + e), wd / ("input." + e))
    with open(wd / "lay.json", "w") as fo, open(wd / "stderr.txt", "wb") as fe:
        subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb")],
                       cwd=ROOT, env=env, stdout=fo, stderr=fe, timeout=cap, check=True)


def job(a):
    b, cap, v0cap, keep = a
    from router.learn import e371_group_table as T
    t0 = time.time()
    base = OUT / "work" / b
    shutil.rmtree(base, ignore_errors=True)
    row = dict(board=b)
    try:
        lay(b, 1, v0cap, base / "V0")
    except subprocess.TimeoutExpired:
        return dict(row, status="slow", secs=round(time.time() - t0, 1)), []
    except subprocess.CalledProcessError as e:
        return dict(row, status="err:V0 rc=%s (see work/%s/V0/stderr.txt)" % (e.returncode, b), secs=round(time.time() - t0, 1)), []
    v0s = round(time.time() - t0, 1)
    try:
        lay(b, 8, cap, base / "BO8")
    except subprocess.TimeoutExpired:
        return dict(row, status="cap", v0_secs=v0s, secs=round(time.time() - t0, 1)), []
    except subprocess.CalledProcessError as e:
        return dict(row, status="err:BO8 rc=%s (see work/%s/BO8/stderr.txt)" % (e.returncode, b), v0_secs=v0s, secs=round(time.time() - t0, 1)), []
    secs = round(time.time() - t0, 1)
    try:
        T.W = OUT / "work"
        rs = T.board(b)
        if rs and "err" in rs[0]:
            return dict(row, status="tableerr:" + rs[0]["err"], v0_secs=v0s, secs=secs), []
        import router.e335_lay_search as e5
        wd = base / "BO8"
        des = FIX / b / "raw.kicad_pcb"
        r = e5.ap().bundles_only(str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb"), str(des))
        row.update(status="ok", v0_secs=v0s, secs=secs, designer_mm=r["designer_mm"], rows=len(rs))
    except Exception as e:
        return dict(row, status="scoreerr:" + str(e)[:80], v0_secs=v0s, secs=secs), []
    if not keep:   # drop the lay boards, keep the variant json (small)
        for p in base.rglob("*.kicad_pcb*"):
            if p.name != "input.kicad_pcb":
                p.unlink()
    return row, rs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["list", "run"])
    ap.add_argument("--max-pads", type=int, default=350)
    ap.add_argument("--boards", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--cap", type=int, default=1500, help="per-board cap of the best-of-8 lay, s")
    ap.add_argument("--v0-cap", type=int, default=120, help="V0 pass cap, s: slower boards are skipped")
    ap.add_argument("--keep-boards", action="store_true", help="keep every variant's lay board (large)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    lst = OUT / "boards.txt"
    if a.cmd == "list":
        bs = [b for b in train_boards() if npads(b) <= a.max_pads and has_designer_copper(b)]
        lst.write_text("\n".join(bs) + "\n")
        print(json.dumps(dict(training=len(train_boards()), eligible=len(bs), max_pads=a.max_pads)))
        return
    bs = a.boards.split(",") if a.boards else lst.read_text().split()
    dev = {p.name[len("pcbench__"):] for p in DEV.iterdir()}
    bs = [b for b in bs if b not in dev]   # never a dev board
    bf = OUT / "boards.jsonl"
    done = {json.loads(l)["board"] for l in open(bf)} if bf.exists() else set()
    bs = [b for b in bs if b not in done]
    if a.limit:
        bs = bs[:a.limit]
    with Pool(a.procs) as pool, open(bf, "a") as fb, open(OUT / "rows.jsonl", "a") as fr:
        for row, rs in pool.imap_unordered(job, [(b, a.cap, a.v0_cap, a.keep_boards) for b in bs]):
            for r in rs:
                fr.write(json.dumps(r) + "\n")
            fr.flush(); fb.write(json.dumps(row) + "\n"); fb.flush()
            print(row["board"][:30], row["status"], row.get("secs"), len(rs), flush=True)


if __name__ == "__main__":
    main()
