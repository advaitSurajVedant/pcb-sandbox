"""E425 two-pass trunk launcher (step 1: written and dry-run only; nothing launched).
Pass 1: router.fr_keepout.v64 (= v63 with PCB_E394=0, PCB_E394_FANOUT=0) on PASS1_SHARE of the board's budget.
Name: for every open of class 'wires' (tools/autopsy.py), each blocker net that has a stored trunk run -> the run of that
net nearest to the open's line (any distance; same test as E416, scripts/e398_cross.py). Those runs are the blockers.
Pass 2: write them as a cut list (data/e417_cut.json format), re-route with PCB_E417_CUT=<list> (the stored plan minus
those runs, matched by net+layer+endpoints) on the rest of the budget, from the input board. Keep the better of the two
boards by open count (pass 1 board if pass 2 is not better).
`name_blockers` is pure (no Freerouting). `--help` starts nothing; `--route IN OUT BUDGET_S SEED PLAN_KEY` is the launch."""
import argparse, importlib.util, json, math, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import trunk_cut as T

PASS1_SHARE = 0.6
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def _pd(p, s):
    a, b = s
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def segdist(s, t):
    if T.inter(s, t):
        return 0.0
    return min(_pd(s[0], t), _pd(s[1], t), _pd(t[0], s), _pd(t[1], s))


def name_blockers(opens, runs):
    """opens: autopsy 'list'; runs: trunk_cut.runs_of(plan segments). -> {run index: [open nets it blocks]}."""
    hit = {}
    for x in opens:
        if x.get('class') != 'wires':
            continue
        ab = (tuple(x['a']), tuple(x['b']))
        for n in x.get('blockers', []):
            cand = [(min(segdist(ab, s) for s in r['segs']), i) for i, r in enumerate(runs) if r['net'] == n]
            if cand:
                hit.setdefault(min(cand)[1], []).append(x['net'])
    return hit


def cut_entry(runs, hit, board):
    return {'board': board, 'runs': [{'old_idx': i, 'net': runs[i]['net'], 'layer': runs[i]['layer'],
                                      'segs': [[list(a), list(b)] for a, b in runs[i]['segs']]} for i in sorted(hit)]}


def _autopsy():
    spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _v64(inp, out, budget_s, env_extra):
    env = dict(os.environ, PCB_E394="0", PCB_E394_FANOUT="0", **env_extra)
    env.pop("PCB_E398_CUT", None)
    subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout.v64", str(inp), str(out), str(int(budget_s)), "0"] + FLAGS,
                   cwd=ROOT, env=env, timeout=budget_s * 1.3 + 300)


def route(inp, out, budget_s, key):
    """Two-pass route. key = stored plan id in data/trunks. Returns dict of what happened."""
    a = _autopsy()
    t0 = time.time()
    p1 = Path(out).with_name("pass1.kicad_pcb")
    _v64(inp, p1, budget_s * PASS1_SHARE, {})
    r1 = a.autopsy(str(p1), str(inp))
    plan = json.load(open(ROOT / "data/trunks/%s.json" % key))
    runs = T.runs_of(plan["segments"])
    hit = name_blockers(r1["list"], runs)
    info = dict(opens1=r1["opens"], named=len(hit))
    if not hit:
        shutil.copy(p1, out)
        return dict(info, pass2="skipped")
    cut = Path(tempfile.mkdtemp(prefix="e425-")) / "cut.json"
    json.dump({key: cut_entry(runs, hit, "")}, open(cut, "w"))
    p2 = Path(out).with_name("pass2.kicad_pcb")
    _v64(inp, p2, max(60, budget_s - (time.time() - t0)), {"PCB_E417_CUT": str(cut)})
    r2 = a.autopsy(str(p2), str(inp)) if p2.exists() else None
    best = p2 if r2 and r2["opens"] < r1["opens"] else p1
    shutil.copy(best, out)
    return dict(info, opens2=r2 and r2["opens"], kept="pass2" if best == p2 else "pass1")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--route", nargs=5, metavar=("IN", "OUT", "BUDGET_S", "SEED", "PLAN_KEY"))
    A = ap.parse_args()
    if A.route:
        i, o, b, _s, k = A.route
        print(json.dumps(route(i, o, float(b), k)))
