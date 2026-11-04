"""E359: lay with both grids and keep the one with more laid mm (router-known: summed lane polyline length).
Used by lane_ribbon_lay when E359_GRID=both. Coarse grid (default) and 0.125 mm grid (E350_MARG=0, E350_G=0.125).
E359_SHARED=1: the fine grid gets only what is left of the E359_LAYCAP clock after the coarse one (floor 120 s)."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ARMS = (("coarse", {}), ("fine", {"E350_MARG": "0", "E350_G": "0.125"}))


def laid_mm(res):
    t = 0.0
    for l in res.get("lanes", []):
        for k in ("pts", "pts2"):
            p = l.get(k) or []
            t += sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 for a, b in zip(p, p[1:]))
    return t


def pick(results):
    """results: list of (name, json or None). Index of the winner (most laid mm; ties -> first); None if all failed."""
    best, bi = -1.0, None
    for i, (_, r) in enumerate(results):
        if r is not None and laid_mm(r) > best + 1e-9:
            best, bi = laid_mm(r), i
    return bi


def run(src, dst):
    cap = float(os.environ.get("E359_LAYCAP", "240")); t0 = time.time(); res = []
    for name, over in ARMS:
        env = dict(os.environ, E359_GRID="", **over)
        if name == "fine" and os.environ.get("E359_SHARED") == "1":
            env["E359_LAYCAP"] = str(max(120.0, cap - (time.time() - t0)))
        out = dst + "." + name
        try:
            p = subprocess.run([sys.executable, "-m", "router.fr_keepout.lane_ribbon_lay", src, out], env=env,
                               capture_output=True, text=True, check=True)
            res.append((name, json.loads(p.stdout.strip().splitlines()[-1])))
        except Exception:
            res.append((name, None))
    bi = pick(res)
    if bi is None:
        raise SystemExit("both grids failed")
    shutil.copy(dst + "." + res[bi][0], dst)
    for n, _ in res:
        Path(dst + "." + n).unlink(missing_ok=True)
    w = res[bi][1]
    w["grid_pick"] = dict(pick=res[bi][0], mm={n: (round(laid_mm(r), 1) if r else None) for n, r in res},
                          secs={n: ((r or {}).get("timing") or {}).get("total_s") for n, r in res})
    print(json.dumps(w))
