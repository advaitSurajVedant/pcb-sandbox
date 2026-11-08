"""E453 same-job launcher: plain v63 vs v63 + E428 block-first whose stage-1 limit is in proportion to the in-block nets.
usage: tools/gpu-run e453 uv run python router/e453_launch.py [--frac 1.0] [--seed 0] [--tag c1] [--dry]
Boards 120-channel and karabas-nano; arms plain / bf, all 4 runs started together (same load). Same flags, budget (frac * v63 route_s) and seed.
Plain = v63 env (PCB_E190, PCB_E329 trunks, PCB_STAGES=1), with PCB_E428/PCB_E428_SHARE removed.
bf = plain + PCB_E428=1 + PCB_E428_SHARE = in-block share of connections (sum over in-block nets of pads-1, over all nets; floor 0.05).
Router rule (fr_keepout/__main__.py): stage-1 job limit = share * time left after setup, so limit ~ budget * share.
Rows: runs/builder/e453/<tag>/rows.jsonl: opens, classes (causes), vias, secs, DRC, share and stage-1 limit used, stage-1 info
(intra_nets, in_dsn, stage1_unrouted, stage1_s, wires_kept). In-block nets routed after stage 1 ~ in_dsn - stage1_unrouted (unrouted counts connections)."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e436_control_launch as C, e428_launch as L8

BOARDS = dict(L8.SHORT)  # --boards picks keys (comma list); default karabas
FLOOR = 0.05


def share_of(inp):
    """In-block share of connections for the input board, from data/blocks and the pad dump (None if no split)."""
    from router.fr_keepout import blockfirst, regions
    bf = blockfirst.load(inp)
    if not bf:
        return None, None
    nets = regions.pad_dump(inp)["nets"]
    conn = {n: max(len(p) - 1, 0) for n, p in nets.items()}
    tot = sum(conn.values())
    intra = sum(conn.get(n, 0) for n in bf["intra"])
    return (max(FLOOR, intra / tot) if tot else None), dict(intra_conn=intra, total_conn=tot, intra_nets=len(bf["intra"]))


def make_env(arm, share):
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1")
    for v in ("PCB_E428", "PCB_E428_SHARE", "PCB_E450", "PCB_E448", "PCB_E453", "PCB_E453_LEAD0", "PCB_E453_BEST"):
        env.pop(v, None)
    if arm == "e453":
        env["PCB_E448"] = "1"; env["PCB_E453"] = "1"; env["PCB_E453_LEAD0"] = "1"; env["PCB_E453_BEST"] = "1"
    return env


def job(x):
    key, arm, bud, tag, seed = x
    from router import e335_lay_search as e5
    b = BOARDS[key]
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    wd = ROOT / "runs/builder/e453" / tag / "work" / (arm + "-" + b)
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    row = dict(exp="E453", board=b, arm=arm, budget_s=bud, tag=tag, seed=seed, load_start=list(os.getloadavg()))
    share = None
    if False:
        share, cnt = share_of(wd / "input.kicad_pcb")
        if share is None:
            return dict(row, status="no_block_split")
        row.update(share=round(share, 4), stage1_limit_s_approx=round(share * bud, 1), **cnt)
    env = make_env(arm, share)
    out = wd / "routed.kicad_pcb"
    argv = C.argv_of(wd, out, bud, seed)
    print("RUN", key, arm, "argv:", " ".join(argv), "env:", {v: env.get(v) for v in ("PCB_E428", "PCB_E428_SHARE", "PCB_STAGES")}, flush=True)
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(argv, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    row["load_end"] = list(os.getloadavg())
    try:
        for ln in (wd / "log.txt").read_text(errors="replace").splitlines():
            if ln.startswith('{"router"'):
                row["block_first"] = json.loads(ln).get("block_first")
    except Exception:
        pass
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    try:  # bundle score: side-by-side mm kept and vias in rows (tools/autopsy.py bundles)
        r2 = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(wd / "input.kicad_pcb"), "--routed", str(out)]
                            + (["--designer", str(des)] if des else []), cwd=ROOT, capture_output=True, text=True, timeout=300)
        row["bundle_score"] = r2.stdout.strip()[-400:]
    except Exception as e:
        row["bundle_err"] = str(e)[:80]
    try:  # DRC guarded as in E436
        from eval import drc, metrics
        rep = drc.run(out, rules_from=wd / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
        vs = [v for v in (rep["report"].get("violations") or []) if not drc._is_excluded(v)]
        row.update(drc_errors=rep.get("errors"), drc_shorts=rep.get("shorts"), mask_bridge=sum(v.get("type") == "solder_mask_bridge" for v in vs))
    except Exception as e:
        row["drc_err"] = str(e)[:80]
    return row


def run(x):
    r = job(x)
    d = ROOT / "runs/builder/e453" / x[3]
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "rows.jsonl", "a") as f:
        f.write(json.dumps(r) + "\n")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tag", default="c1")
    ap.add_argument("--boards", default="karabas")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    BOARDS = {k: BOARDS[k] for k in a.boards.split(",")}
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    jobs = [(k, arm, round(a.frac * rec["pcbench__" + BOARDS[k]]["route_s"]), a.tag, a.seed) for k in BOARDS for arm in ("plain", "e453")]
    if a.dry:
        from router import e335_lay_search as e5
        for k, arm, bud, tag, seed in jobs:
            share = None
            if False:
                share, cnt = share_of(e5.board_paths(BOARDS[k])[1])
            e = make_env(arm, share or 0)
            print(k, arm, "budget_s", bud, "share", share and round(share, 4), "stage1~s", share and round(share * bud),
                  "argv", " ".join(C.argv_of(Path("<wd>"), Path("<wd>/routed.kicad_pcb"), bud, seed))[:90],
                  {v: e.get(v) for v in ("PCB_E448", "PCB_E453", "PCB_E453_LEAD0", "PCB_E453_BEST")})
        sys.exit(0)
    bad = 0
    with Pool(len(jobs)) as p:
        for r in p.imap_unordered(run, jobs, chunksize=1):
            bad += r.get("status") != "ok"
            print(json.dumps({k: r.get(k) for k in ("board", "arm", "status", "opens", "share", "mask_bridge")}), flush=True)
    sys.exit(1 if bad else 0)
