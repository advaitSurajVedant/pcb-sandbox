"""E608 launcher: the E601 fallback for every board of place-v2-rs2 (35 boards x 3 runs), one job, alone, router v74.
Reuses router.e601_fallback_launch (own pick, place_search 300 s, --v4 --wide --copper-contact, final route v74, the other
candidates in trial order while unclean). Fallback ON for every board. Rows -> runs/e608/rows.jsonl (board, run, opens,
shorts, drc, candidate, fallback_fired, kept, input sha, router, argv). Resumable (done board/run pairs are skipped).
usage: uv run python router/e608_launch.py --dry | --go [--boards a,b] [--runs 3]"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e601_fallback_launch as F  # noqa: E402

OUT = ROOT / "runs/e608"
SUITE = ROOT / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2"
RECORD = ROOT / "runs/e599/record.json"
ROUTER_MODULE = "router.fr_keepout.v74"
F.OUT = OUT
F.FALLBACK = True


def boards_all():
    return sorted(p.name for p in SUITE.iterdir() if p.is_dir())


def sha_in(b):
    return hashlib.sha1((SUITE / b / "place" / "input.kicad_pcb").read_bytes()).hexdigest()[:12]


def route_fn(board, name, run, d):
    from router import e597_loop_launch as E
    return E.route(board, "FB-" + name, run, d, "e608", OUT, 0)


def gates():
    bad = []
    for hb in ROOT.glob("runs/jobs/*/heartbeat"):
        jd = hb.parent
        try:
            if "e608_launch" in (jd / "cmd.txt").read_text():
                continue
        except OSError:
            pass
        if time.time() - os.path.getmtime(hb) < 120:
            bad.append("another job is alive: " + jd.name)
    return bad


def dry(boards, runs):
    OUT.mkdir(parents=True, exist_ok=True)
    rec = json.load(open(RECORD)) if RECORD.is_file() else {}
    rows = []
    for b in boards:
        for r in range(runs):
            rows.append({"board": b, "run": r, "input_sha": sha_in(b), "router": ROUTER_MODULE,
                         "fallback": F.FALLBACK, "record_clean3": (rec.get(b) or {}).get("clean3")})
    (OUT / "plan.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    print(json.dumps({"rows": len(rows), "boards": len(boards), "runs": runs, "plan": "runs/e608/plan.jsonl",
                      "router": sorted({x["router"] for x in rows}), "fallback": sorted({x["fallback"] for x in rows}),
                      "record_clean3": sum(1 for b in boards if (rec.get(b) or {}).get("clean3")),
                      "gate_problems": gates()}))


def go(boards, runs):
    from router import e589_launch as L
    from router.search import place_search as ps
    os.environ["PCB_STAGES"] = "1"
    L.OUT = OUT
    rows_f = OUT / "rows.jsonl"
    rows_f.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if rows_f.is_file():
        for line in open(rows_f):
            j = json.loads(line)
            done.add((j["board"], j["run"]))
    argv = sys.argv[:]
    shas = {}

    def emit(r):
        r = dict(r, input_sha=shas.get(r["board"]), router_module=ROUTER_MODULE, argv=argv)
        with open(rows_f, "a") as f:
            f.write(json.dumps(r) + "\n")
        keys = ("board", "run", "candidate", "opens", "shorts", "drc", "route_s", "kept", "fallback_fired")
        print(json.dumps({k: r.get(k) for k in keys}), flush=True)

    for b in boards:
        pl = SUITE / b / "place"
        shas[b] = sha_in(b)
        for run in range(runs):
            if (b, run) in done:
                continue
            wd = OUT / "pick" / b / ("r%d" % run)
            if wd.exists():
                shutil.rmtree(wd)
            wd.mkdir(parents=True)
            lay = wd / "placed.kicad_pcb"
            log = ps.search(str(pl / "input.kicad_pcb"), str(pl / "fixed.json"), str(lay), F.SEARCH_S, str(wd / "work"),
                            pair=True, copper_contact=True, v4=True, wide=True, trial_router="v21",
                            open_moves=False, pin_rows=False)
            (wd / "search.json").write_text(json.dumps(log))
            F.fallback_route(b, run, wd, log, wd / "work", route_fn, emit, True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--boards", default="")
    ap.add_argument("--runs", type=int, default=3)
    a = ap.parse_args()
    allb = boards_all()
    boards = [b for b in allb if not a.boards or b in a.boards.split(",")]
    if a.go:
        bad = gates()
        if bad:
            print(json.dumps({"gate": "FAIL", "problems": bad}))
            sys.exit(2)
        go(boards, a.runs)
    else:
        dry(boards, a.runs)


if __name__ == "__main__":
    main()
