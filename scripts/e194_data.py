"""E194 step 1: per-connection labels averaged over R repeat runs of Router v40 (e14 board time, board rules on, default via cost).
usage: e194_data.py plan [N=40] [NBIG=8] [P=12] -> pick boards (train split only), write runs/builder/e194/plan.json, print projected hours
       e194_data.py one <board> <rep> [budget_s] -> route once + autopsy -> runs/builder/e194/r<rep>/rows/<board>.{jsonl,sum.json}
       e194_data.py agg <board>                 -> merge the reps of a board -> runs/builder/e194/labels/<board>.jsonl + .sum.json
       e194_data.py run [P=12] [REPS=3] [--cap S] [--only a,b] -> every job of the plan, longest first, resumable, then agg
Labels (per connection): open_frac = share of runs where it was open; cause = majority autopsy class among its open runs
(free/via/wires/walled), none if never open; runs = how many runs had it. Per board: opens of each run and their spread.
Boards: train split of runs/builder/e076/splits.json only (never dev-v2/place-v2/holdout). Rules: eval/rulesets.make on an empty
project (fab standard) as E184, PCB_WITH_RULES=1."""
import importlib.util, json, os, shutil, subprocess, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("e167", root / "scripts/e167_data.py")
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
OUT = root / "runs/builder/e194"
if "--out" in sys.argv:   # dry runs: --out runs/builder/e194dry
    i = sys.argv.index("--out")
    OUT = root / sys.argv[i + 1]
    del sys.argv[i:i + 2]
PLAN = OUT / "plan.json"


def e14(c):
    return int(min(14400, max(600, 6 * c)))


def key(r):
    return json.dumps([r["net"], [round(x, 2) for x in r["a"]], [round(x, 2) for x in r["b"]]])


def prep(name, w):
    from eval import rulesets
    from router.fr_keepout import keepout
    w.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(E.DATA / name / "unrouted.kicad_pcb", w / "input.kicad_pcb")
    stub = w / "stub.kicad_pro"
    stub.write_text(json.dumps({"board": {"design_settings": {"rules": {}}}, "net_settings": {"classes": []}}))
    pro, dru, _ = rulesets.make(w / "input.kicad_pcb", stub, frozenset())
    (w / "input.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
    (w / "input.kicad_dru").write_text(dru)
    return keepout.board_minima(w / "input.kicad_pro")


def one(name, rep, budget=None):
    rd = OUT / f"r{rep}"
    if (rd / "rows" / f"{name}.sum.json").exists():
        return json.loads((rd / "rows" / f"{name}.sum.json").read_text())
    E.OUT = rd
    w = rd / "work" / name
    m = prep(name, w)
    c = len(E.A.ratsnest(E.A.parse_board(w / "input.kicad_pcb")))
    b = budget or e14(c)
    env = dict(os.environ, PCB_STAGES="0", PCB_WITH_RULES="1")
    t0 = time.time()
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
                            str(b), "0"] + E.FLAGS, cwd=root, env=env, stdout=lo, stderr=er)
    s = {"budget_s": b, "used_budget_s": b, "exit": r.returncode, "route_s": round(time.time() - t0), "minima": m, "rep": rep}
    if not (w / "routed.kicad_pcb").exists():
        return {"board": name, "error": "no routed board", **s}
    summ = E.make_rows(name, s)
    summ["unlabeled_added"] = fill_missing(name, w, rd)
    (rd / "rows" / f"{name}.sum.json").write_text(json.dumps(summ))
    return summ


def fill_missing(name, w, rd):
    """e167's rows skip input connections that are neither joined by copper nor in the autopsy open list (mostly GND/GNDA done
    through a pour). Add them as label done_other so every input connection has one row in every run."""
    bi = E.A.parse_board(w / "input.kicad_pcb")
    seg = E.A.ratsnest(bi, max_pads=5000)
    f = rd / "rows" / f"{name}.jsonl"
    rows = [json.loads(x) for x in f.open()]
    have = {key(r) for r in rows}
    k = lambda x: json.dumps([bi["nets"][x[4]], [round(v, 2) for v in x[:2]], [round(v, 2) for v in x[2:4]]])
    miss = [x for x in seg if k(x) not in have]
    if miss:
        fe = E.feats(bi, miss, bi["bbox"])
        nl = len(bi["layers"])
        with open(f, "a") as fo:
            for x, ft in zip(miss, fe):
                fo.write(json.dumps(dict(ft, board=name, net=bi["nets"][x[4]], a=x[:2], b=x[2:4], label="done_other", layers=nl,
                                         board_conns=len(seg))) + "\n")
    return len(miss)


def agg(name):
    runs = []
    for rd in sorted(OUT.glob("r*")):
        f = rd / "rows" / f"{name}.jsonl"
        if f.exists():
            runs.append((rd.name, [json.loads(x) for x in f.open()]))
    if not runs:
        return None
    n = len(runs)
    per, base = {}, {}
    for rn, rows in runs:
        for r in rows:
            k = key(r)
            base.setdefault(k, r)
            per.setdefault(k, []).append(r["label"])
    out = []
    for k, labs in per.items():
        op = [l for l in labs if l.startswith("open_")]
        cause = Counter(op).most_common(1)[0][0][5:] if op else "none"
        r = {x: v for x, v in base[k].items() if x not in ("label", "blockers")}
        r.update(open_frac=round(len(op) / n, 3), cause=cause, runs=len(labs), reps=n, labels=labs)
        out.append(r)
    (OUT / "labels").mkdir(parents=True, exist_ok=True)
    with open(OUT / "labels" / f"{name}.jsonl", "w") as fo:
        for r in out:
            fo.write(json.dumps(r) + "\n")
    opens = [sum(1 for r in rows if r["label"].startswith("open_")) for _, rows in runs]
    ever = sum(1 for r in out if r["open_frac"] > 0)
    summ = {"board": name, "reps": n, "opens_per_run": opens, "spread": max(opens) - min(opens), "conns": len(out),
            "ever_open": ever, "always_open": sum(1 for r in out if r["open_frac"] == 1),
            "mixed": sum(1 for r in out if 0 < r["open_frac"] < 1),
            "cause_counts": dict(Counter(r["cause"] for r in out if r["cause"] != "none"))}
    (OUT / "labels" / f"{name}.sum.json").write_text(json.dumps(summ))
    return summ


def plan(n, nbig, P, reps=3):
    sp = json.load(open(root / "runs/builder/e076/splits.json"))
    cand = []
    for name in sorted(sp["train"]):
        p = E.DATA / name / "unrouted.kicad_pcb"
        if not p.exists():
            continue
        try:
            c = len(E.A.ratsnest(E.A.parse_board(p)))
        except Exception:
            continue
        if 150 <= c <= 1500:
            cand.append([name, c])
    cand.sort(key=lambda r: r[1])
    big, rest = cand[-nbig:], cand[:-nbig]
    k = n - nbig
    mid = [rest[round(i * (len(rest) - 1) / (k - 1))] for i in range(k)] if len(rest) > k else rest
    rows = [[a, c, e14(c)] for a, c in mid + big]
    while sum(r[2] for r in rows) * reps / P > 10 * 3600 and len(rows) > nbig:   # over 10 h: drop mid boards, largest first
        i = max((i for i, r in enumerate(rows[:-nbig])), key=lambda i: rows[i][2])
        rows.pop(i)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(PLAN, "w"))
    tot = sum(r[2] for r in rows)
    print(json.dumps({"candidates": len(cand), "boards": len(rows), "big": [r[:2] for r in rows[-nbig:]],
                      "n_1000plus": sum(1 for r in rows if r[1] >= 1000), "sum_budget_s": tot,
                      "projected_hours": round(tot * reps / P / 3600, 2), "P": P, "longest_job_h": round(max(r[2] for r in rows) / 3600, 2)}))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
    a = [x for x in sys.argv[2:]]
    if mode == "plan":
        plan(int(a[0]) if a else 40, int(a[1]) if len(a) > 1 else 8, int(a[2]) if len(a) > 2 else 12)
    elif mode == "one":
        r = one(a[0], int(a[1]), int(a[2]) if len(a) > 2 else None)
        print(json.dumps({k: r.get(k) for k in ("board", "rep", "opens", "autopsy_classes", "route_s", "error")}))
    elif mode == "agg":
        print(json.dumps(agg(a[0])))
    else:
        cap = int(a[a.index("--cap") + 1]) if "--cap" in a else None
        only = a[a.index("--only") + 1].split(",") if "--only" in a else None
        pos = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--cap", "--only"))]
        P = int(pos[0]) if pos else 12
        reps = int(pos[1]) if len(pos) > 1 else 3
        rows = [r for r in json.load(open(PLAN)) if not only or r[0] in only]
        rows.sort(key=lambda r: -r[2])
        jobs = [(r[0], rep, min(r[2], cap) if cap else r[2]) for r in rows for rep in range(1, reps + 1)]
        def sub(j):   # one process per job: e167's make_rows keeps its output dir in a module global
            r = subprocess.run(["uv", "run", "python", "scripts/e194_data.py", "one", j[0], str(j[1]), str(j[2])] +
                               (["--out", str(OUT.relative_to(root))] if OUT != root / "runs/builder/e194" else []),
                               cwd=root, capture_output=True, text=True)
            return {"error": r.stderr[-300:]} if r.returncode else {}
        with ThreadPoolExecutor(P) as ex:
            res = list(ex.map(sub, jobs))
        sums = [agg(r[0]) for r in rows]
        (OUT / "labels").mkdir(parents=True, exist_ok=True)
        with open(OUT / "labels.jsonl", "w") as fo:
            for r in rows:
                f = OUT / "labels" / f"{r[0]}.jsonl"
                if f.exists():
                    fo.write(f.read_text())
        json.dump([s for s in sums if s], open(OUT / "boards.json", "w"))
        print(json.dumps({"done": len(res), "errors": sum(1 for x in res if "error" in x), "boards": len(rows)}))
