"""E074: route the 17 boards of runs/builder/e074/plan.json with the traffic-plan switch on (bundle core inside the
plan's corridors, then Freerouting with Router v40's frozen settings). Informational numbers.
usage: [uv run] python router/e074_route.py [--dry] [--core-only] [--boards a,b] [--budget 600] [--jobs 4] [--tag name]
         [--prior /abs/model.pt [--w 1.0]]
  --prior      E076 (default off = same as route17b): corridor prior from the trained model costs the planner's tiles; needs
               torch, so start with uv run python (the pcbnew steps run in /usr/bin/python3 subprocesses)
  --dry        load every board (pcbnew), check its rule files and the planner input, stop before Freerouting
  --core-only  plan + lay bundles only (no Freerouting), DRC on the laid copper: the step-2 dry run
Output: runs/builder/e074/<tag>/rows.jsonl (one row per board) and <tag>.json; one summary line on stdout.
Row: board, set, opens_v40 (plan.json n_opens), opens, shorts, clearance, errors, seconds, laid (tracks), core (made
connections), bundles planned/laid/skipped."""
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PLAN = ROOT / "runs/builder/e074/plan.json"


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


def prep(row, wd):
    """Work dir with input.kicad_pcb (the placed board) + the input's rule files (designers' rules never used)."""
    src = ROOT / row["input"]
    wd.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, wd / "input.kicad_pcb")
    rules = src.parent / "input.kicad_pro"
    for ext in (".kicad_pro", ".kicad_dru"):
        r = src.parent / ("input" + ext)
        if r.is_file():
            shutil.copyfile(r, wd / ("input" + ext))
    return wd / "input.kicad_pcb", rules.is_file()


def drc(pcb, out):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error",
                    "--output", str(out), str(pcb)], capture_output=True, text=True, timeout=900)
    d = json.loads(Path(out).read_text())
    c = Counter(v["type"] for v in d["violations"])
    return dict(c), len(d.get("unconnected_items", []))


def prior_pen(inp, wd, prior, w):
    """extract (pcbnew) then the prior's tile costs (torch) -> wd/pen.json; returns (chunks with a prior, chunks)."""
    mj, pj = wd / "m.json", wd / "pen.json"
    r = subprocess.run(["/usr/bin/python3", "-m", "router.learn.corridor.pencache", "extract", str(inp), str(mj)],
                       capture_output=True, text=True, cwd=ROOT, timeout=600)
    if r.returncode:
        raise RuntimeError("extract: " + r.stderr[-200:])
    r = subprocess.run([sys.executable, "-m", "router.learn.corridor.pencache", "pen", str(mj), prior, str(w), str(pj)],
                       capture_output=True, text=True, cwd=ROOT, timeout=900)
    if r.returncode:
        raise RuntimeError("pen: " + r.stderr[-200:])
    return json.loads(r.stdout.strip().splitlines()[-1]), pj


def one(row, tag, budget, core_only, prior=None, w=1.0):
    name = row["board"]
    wd = ROOT / "runs/builder/e074" / tag / name
    inp, has_pro = prep(row, wd)
    out = wd / "out.kicad_pcb"
    t0 = time.monotonic()
    cmd = ["/usr/bin/python3", "-m", "router.bundle_core", str(inp), str(out), str(budget), "0", "--traffic-plan"]
    if core_only:
        cmd.append("--core-only")
    env = None
    pri = None
    if prior:
        try:
            pri, pj = prior_pen(inp, wd, prior, w)
            env = dict(os.environ, PCB_PRIOR_PEN=str(pj))
        except Exception as e:  # noqa: BLE001
            return dict(board=name, set=row["set"], opens_v40=row["n_opens"], error="prior " + repr(e)[:300])
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, timeout=budget + 600, env=env)
    dt = round(time.monotonic() - t0)
    (wd / "run.log").write_text(r.stdout + "\n" + r.stderr[-3000:])
    res = dict(board=name, set=row["set"], opens_v40=row["n_opens"], seconds=dt, rules_file=has_pro, prior_chunks=pri)
    try:
        st = json.loads(r.stdout.strip().splitlines()[-1])
        tr = st.get("traffic") or {}
        res.update(laid=st.get("tracks_written"), core=st.get("core_total"), conns=st.get("conns"),
                   bundles=tr.get("bundles"), bundles_laid=tr.get("bundles_placed"),
                   skipped_overfull=tr.get("bundles_skipped_overfull"), skipped_nopath=tr.get("bundles_skipped_nopath"),
                   no_fit=tr.get("bundles_no_corridor_fit"), plan_s=tr.get("plan_s"),
                   plan_overfull=tr.get("plan_overfull"), handoff_rc=st.get("handoff_rc"),
                   obo={k: v for k, v in tr.items() if k.startswith("one_by_one")})
        c, unc = drc(out, wd / "drc.json")
        res.update(shorts=c.get("shorting_items", 0), clearance=c.get("clearance", 0), errors=sum(c.values()),
                   opens=unc, types=c)
    except Exception as e:  # noqa: BLE001
        res["error"] = (repr(e) + " " + r.stderr[-200:])[:400]
    return res


def dry(rows):
    """Load every board with pcbnew + the planner's extract; no routing."""
    out = []
    for row in rows:
        try:
            from router.plan import extract
            m = extract.extract(str(ROOT / row["input"]))
            ok = (ROOT / row["input"]).parent.joinpath("input.kicad_pro").is_file()
            out.append(dict(board=row["board"], conns=len(m["conns"]), rules_file=ok))
        except Exception as e:  # noqa: BLE001
            out.append(dict(board=row["board"], error=repr(e)[:200]))
    return out


def main():
    rows = json.load(open(PLAN))
    sel = arg("--boards")
    if sel:
        want = sel.split(",")
        rows = [r for r in rows if r["board"] in want]
    if "--dry" in sys.argv:
        if "--inproc" not in sys.argv:  # pcbnew lives in the system python, not in the uv env
            r = subprocess.run(["/usr/bin/python3", __file__, "--dry", "--inproc"] + sys.argv[1:], capture_output=True,
                               text=True, cwd=ROOT)
            sys.stdout.write(r.stdout[-2000:])
            sys.stderr.write(r.stderr[-500:])
            sys.exit(r.returncode)
        res = dry(rows)
        bad = [x for x in res if "error" in x or not x["rules_file"]]
        print(json.dumps(dict(boards=len(res), bad=len(bad), bad_head=bad[:3])))
        sys.exit(1 if bad else 0)
    core_only = "--core-only" in sys.argv
    prior, w = arg("--prior"), float(arg("--w", "1.0"))
    if prior:  # fail at start, clearly
        if not Path(prior).is_absolute() or not Path(prior).is_file():
            sys.exit("e074_route: --prior model not found (need an absolute path): " + prior)
        try:
            import torch  # noqa: F401
        except ImportError:
            sys.exit("e074_route: --prior needs torch: start with uv run python")
    tag = arg("--tag", "dry3" if core_only else "route17")
    budget = int(arg("--budget", "300" if core_only else "600"))
    jobs = int(arg("--jobs", "1" if core_only else "4"))
    d = ROOT / "runs/builder/e074" / tag
    d.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(lambda r: one(r, tag, budget, core_only, prior, w), rows))
    with open(d / "rows.jsonl", "w") as f:
        for x in res:
            f.write(json.dumps(x) + "\n")
    summ = dict(n=len(res), shorts=sum(x.get("shorts", 0) or 0 for x in res),
                clearance=sum(x.get("clearance", 0) or 0 for x in res),
                errors_rows=sum(1 for x in res if "error" in x),
                opens_now=sum(x.get("opens", 0) or 0 for x in res), opens_v40=sum(x["opens_v40"] for x in res))
    json.dump(dict(summary=summ, rows=res), open(ROOT / "runs/builder/e074" / (tag + ".json"), "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
