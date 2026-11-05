"""E369: best-of-K whole-board plan pick. PCB_PLAN_BEST_OF=K (K>=2) in lane_ribbon_lay's main: lay the default plan and K-1
seeded plan variants (E365_VAR=1..K-1), each with the lay alone, keep the one with most laid mm (router-known; default wins ties).
PCB_PLAN_KEEP=1 keeps each variant's board as <dst>.v<k> and json as <dst>.v<k>.json (for offline scoring)."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
from router.fr_keepout.lay_both import laid_mm


def own_sbs(src, lay):
    """Router-known score: mm over which sibling wires of each bundle (found from pads/nets of src) run side by side in lay."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy_pick", Path(__file__).resolve().parents[2] / "tools/autopsy.py")
    A = importlib.util.module_from_spec(sp); sys.modules["autopsy_pick"] = A; sp.loader.exec_module(A)
    bi = A.parse_board(Path(src)); seg = A.ratsnest(bi, max_pads=5000)
    by = A._segs_by_net(A.parse_board(Path(lay))); tot = 0.0
    for bd in A.find_bundles(bi, src, seg):
        n = bd["nets"]; pp = min(bd["pitch_a"], bd["pitch_b"])
        tot += sum(A._side_by_side(by.get(n[i]), by.get(n[i + 1]), pitch=pp) for i in range(len(n) - 1))
    return tot


def run(src, dst):
    K = int(os.environ["PCB_PLAN_BEST_OF"]); keep = os.environ.get("PCB_PLAN_KEEP") == "1"
    def lay(k):
        env = dict(os.environ, PCB_PLAN_BEST_OF="")
        env.pop("E365_VAR", None)
        if k:
            env["E365_VAR"] = str(k)
        out = "%s.v%d" % (dst, k); t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-m", "router.fr_keepout.lane_ribbon_lay", src, out], env=env,
                               capture_output=True, text=True, check=True)
            r = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            r = None
        return r, round(time.time() - t0, 1)
    # E369 s5: variants are independent subprocesses; lay them at once (workers = min(K, cores//2)); results equal the serial ones
    nw = max(1, min(K, (os.cpu_count() or 2) // 2)) if os.environ.get("PCB_PLAN_PAR", "1") == "1" else 1
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(nw) as ex:
        out_ = list(ex.map(lay, range(K)))
    res = [o[0] for o in out_]; secs = [o[1] for o in out_]
    best, bi = -1.0, None
    sbs = os.environ.get("PCB_PLAN_PICK") == "sbs"   # E369 s3: pick by own side-by-side mm (default: laid mm)
    scores = [None] * K
    for i, r in enumerate(res):
        if r is None:
            continue
        scores[i] = own_sbs(src, "%s.v%d" % (dst, i)) if sbs else laid_mm(r)
        if scores[i] > best + 1e-9:
            best, bi = scores[i], i
    if bi is None:
        raise SystemExit("all plan variants failed")
    fo = os.environ.get("PCB_PLAN_FORCE", "")   # test only: take variant k instead of the best
    if fo and res[int(fo)] is not None:
        bi = int(fo)
    shutil.copy("%s.v%d" % (dst, bi), dst)
    for k in range(K):
        if keep:
            if res[k] is not None:
                Path("%s.v%d.json" % (dst, k)).write_text(json.dumps(res[k]))
        else:
            Path("%s.v%d" % (dst, k)).unlink(missing_ok=True)
    w = res[bi]
    w["plan_pick"] = dict(pick=bi, mm=[round(laid_mm(r), 1) if r else None for r in res], secs=secs, pick_by="sbs" if sbs else "laid", scores=[round(x, 1) if x is not None else None for x in scores])
    print(json.dumps(w))
