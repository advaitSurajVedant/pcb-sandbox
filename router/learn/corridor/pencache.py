"""E076: hand the corridor prior to the route job across the python split (pcbnew = system python 3.11, torch = uv 3.12).
  /usr/bin/python3 -m router.learn.corridor.pencache extract BOARD M.json     (pcbnew)
  uv run python    -m router.learn.corridor.pencache pen M.json MODEL W PEN.json  (torch): the planner's own prior call, captured
In the bundle step, router.plan.follow reads PEN.json when env PCB_PRIOR_PEN is set (default unset = no prior)."""
import json
import sys


class _Done(Exception):
    pass


def pen(mjson, model, w, out):
    from router.learn.corridor.prior import Prior
    from router.plan.traffic import plan
    m = json.load(open(mjson))
    pr = Prior(model)
    got = []

    def hook(m_, g_, ch_):
        got.append(pr.chunk_pen(m_, g_, ch_, w))
        raise _Done
    try:
        plan(m, 60.0, prior=hook)
    except _Done:
        pass
    json.dump(got[0], open(out, "w"))
    return sum(1 for x in got[0] if x is not None), len(got[0])


def netpens(mjson, model, out):
    """E098: per-net -log(p+1e-3) maps (3,H,W: F, B, via; float16) on the planner's grid, for the bus core's corridor
    search. Writes npz: 'grid' = json [x0, y0, T, W, H], 'n:<net>' arrays. Returns the number of nets."""
    import numpy as np
    from router.learn.corridor.prior import Prior
    from router.plan.traffic import plan
    m = json.load(open(mjson))
    pr = Prior(model)
    got = []

    def hook(m_, g_, ch_):
        got.append((g_, pr.net_pen(m_, g_, 1.0)))
        raise _Done
    try:
        plan(m, 60.0, prior=hook)
    except _Done:
        pass
    g, by = got[0]
    arrs = {"n:" + n: a.astype(np.float16) for n, a in by.items()}
    arrs["grid"] = np.array(json.dumps([g["x0"], g["y0"], g["T"], g["W"], g["H"]]))
    np.savez_compressed(out, **arrs)
    return len(by)


if __name__ == "__main__":
    if sys.argv[1] == "netpens":
        print(netpens(sys.argv[2], sys.argv[3], sys.argv[4]))
    elif sys.argv[1] == "extract":
        from router.plan.extract import extract
        json.dump(extract(sys.argv[2]), open(sys.argv[3], "w"))
    else:
        print(json.dumps(pen(sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5])))
