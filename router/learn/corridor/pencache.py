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


if __name__ == "__main__":
    if sys.argv[1] == "extract":
        from router.plan.extract import extract
        json.dump(extract(sys.argv[2]), open(sys.argv[3], "w"))
    else:
        print(json.dumps(pen(sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5])))
