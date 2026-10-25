"""E084 (opt-in `--learned-vias`): after v40's fallback, the grouped-via finisher with the E076 network's via spots.

Everything is computed live on CPU (no PCB_VIA_CACHE): pcbnew extract (system python) -> per-net crop -> network
via channel -> grouped_vias.run(..., "alone", site_score="learned"). Kept only if (shorts, opens, errors) do not
get worse; else `out` is left byte-identical. Model: runs/builder/e076/train/t1/model.pt (sha256 pinned)."""
from __future__ import annotations

import hashlib
import json
import os
import pickle
import shutil
import subprocess
import time
from pathlib import Path

MODEL = "runs/builder/e076/train/t1/model.pt"
MODEL_SHA256 = "ebe3e34fb305da49554f4e4d876d6b6147ba7ec03fdaaaf1d5b8e0af10bc1420"
ENABLED = False
MIN_S = 15.0


def build_cache(inp, work: Path) -> dict:
    from router.learn.corridor.prior import Prior, board_maps, net_crop
    from router.plan.traffic import build_grid
    mj = work / "via.m.json"
    r = subprocess.run(["/usr/bin/python3", "-m", "router.learn.corridor.pencache", "extract", str(inp), str(mj)],
                       capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise RuntimeError("extract: " + r.stderr[-200:])
    m = json.load(open(mj))
    g = build_grid(m)
    bm = board_maps(m, g)
    crops = {}
    for n in sorted({c["net"] for c in m["conns"]}):
        c = net_crop(bm, g, n)
        if c is not None:
            crops[n] = c
    P = Prior(MODEL, "cpu").predict([c[0] for c in crops.values()])
    out = {"grid": {k: g[k] for k in ("W", "H", "T", "x0", "y0")}, "nets": {}}
    for (n, (_, (ox, oy, S, k))), p in zip(crops.items(), P):
        out["nets"][n] = (ox, oy, S, k, p[2].astype("float32"))
    return out


def learned_vias(out, inp, work: Path, deadline: float) -> dict:
    """deadline: time.monotonic() value. Edits `out` in place only on a non-worse result."""
    from router.finish import grouped_vias as G
    from router.fr_keepout import reroute
    t0 = time.monotonic()
    info: dict = {"model": MODEL, "sha256": MODEL_SHA256}
    if hashlib.sha256(Path(MODEL).read_bytes()).hexdigest() != MODEL_SHA256:
        return {**info, "error": "model sha256 mismatch"}
    out, work = Path(out), Path(work)
    cache = work / "via_cache.pkl"
    pickle.dump(build_cache(inp, work), open(cache, "wb"))
    info["cache_s"] = round(time.monotonic() - t0, 1)
    left = deadline - time.monotonic()
    if left < MIN_S:
        return {**info, "skipped": "time"}
    tmp = work / "learned_vias.kicad_pcb"
    os.environ["PCB_VIA_CACHE"] = str(cache)
    try:
        st = G.run(out, inp, tmp, "alone", None, left - 5.0, "learned", log=lambda *a: None)
    finally:
        os.environ.pop("PCB_VIA_CACHE", None)
    info["via_opens"], info["closed"], info["vias_added"] = st["via_opens"], st["closed"], st["vias_added"]
    if st["closed"] and tmp.exists():
        before, after = reroute._score(out, inp, work), reroute._score(tmp, inp, work)
        info["score_before"], info["score_after"] = list(before), list(after)
        if all(a <= b for a, b in zip(after, before)) and after != before:
            shutil.copyfile(tmp, out)
            info["kept"] = True
        else:
            info["kept"] = False
    info["s"] = round(time.monotonic() - t0, 1)
    return info
