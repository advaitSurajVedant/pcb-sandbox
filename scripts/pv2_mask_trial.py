"""pcb-h5nb part 2 [measure] (informational): fresh 300 s routes of the placement-v4 boards with COND yes, both sides on the
same placed board. OFF = fr-keepout command of the pin; ON = the same command + --mask-clearance. Both sides run the
tree of 5a50705 (v22; the flag is off by default, so OFF is v21's command), eval commit cce1b7c, seed 0, scored by
eval.e2e.score. The only difference between the sides is the flag.

usage (uv run python):
  scripts/pv2_mask_trial.py check            OFF side on the fewest-connection COND-yes board; open vs stored a and b
  scripts/pv2_mask_trial.py wave K           route rep K (1 or 2): ON and OFF of every COND-yes board, 4 at a time
  scripts/pv2_mask_trial.py score            table.tsv, summary.json
"""
import csv
import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "runs/builder"
OUT = B / "pv2-deleted-type"
SETS = {"pool31": B / "pool-v2-route", "b6": B / "pool-v2-b6/v4"}
PL = B / "pl"
CPUS = "8-15,24-31"
COMMIT, EVAL_COMMIT = "5a50705", "cce1b7c"
LOAD_LIMIT = 8.0
BASE_CMD = ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}"]


def setof(b):
    return {r["board"]: r["set"] for r in csv.DictReader(open(B / "pool-open-stage/table.tsv"), delimiter="\t")}[b]


def cond_boards():
    rows = list(csv.DictReader(open(OUT / "types.tsv"), delimiter="\t"))
    st = {r["board"]: r for r in csv.DictReader(open(ROOT / "runs/lead/plan-053748/stage.tsv"), delimiter="\t")}
    yes = [r["board"] for r in rows if r["COND"] == "yes"]
    yes.sort(key=lambda b: -min(int(st[b]["open_a"]), int(st[b]["open_b"])) / int(st[b]["conn"]))
    return yes[:6], st


def placed_of(b):
    return SETS[setof(b)] / b / "wd/placed.kicad_pcb"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def one(b, side, k):
    sys.path.insert(0, str(ROOT))
    from eval import e2e
    cmd = list(BASE_CMD) + (["--mask-clearance"] if side == "on" else [])
    pin = {**e2e.pin(COMMIT, EVAL_COMMIT, 300.0, 0), "command": cmd,
           "name": "fr-keepout v22 " + ("+ --mask-clearance" if side == "on" else "(flag off = v21 command)")}
    d = OUT / "routes" / b / ("%s%d" % (side, k))
    row = e2e.score(PL / b / "input.kicad_pcb", PL / b / "fixed.json", placed_of(b), d / "wd", pin)
    (d / "wd/row.json").write_text(json.dumps(row, indent=1))
    print(json.dumps(e2e.brief(row))[:2000])


def run_one(job, load1):
    b, side, k = job
    d = OUT / "routes" / b / ("%s%d" % (side, k))
    if (d / "row.json").exists():
        return
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    p = subprocess.run(["taskset", "-c", CPUS, "uv", "run", "python", __file__, "_one", b, side, str(k)], cwd=ROOT,
                       capture_output=True, text=True, timeout=900)
    try:
        row = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        row = {"error": (p.stderr or p.stdout)[-300:]}
    row["wall_s"] = round(time.time() - t0, 1)
    row["load1"] = load1
    row["load1_end"] = float(open("/proc/loadavg").read().split()[0])
    (d / "row.json").write_text(json.dumps(row))


def run_jobs(jobs):
    load1 = float(open("/proc/loadavg").read().split()[0])
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: run_one(j, load1), jobs))
    print(json.dumps({"jobs": len(jobs), "load1_start": load1, "load1_end": float(open("/proc/loadavg").read().split()[0])}))


def score():
    boards, st = cond_boards()
    rows = []
    for b in boards:
        for side in ("off", "on"):
            for k in (1, 2):
                f = OUT / "routes" / b / ("%s%d" % (side, k)) / "row.json"
                r = json.load(open(f)) if f.exists() else None
                rec = {"board": b, "side": side, "rep": k, "conn": int(st[b]["conn"]),
                       "open_a": int(st[b]["open_a"]), "open_b": int(st[b]["open_b"]),
                       "sha_equal_route_a": sha(placed_of(b)) == sha(placed_of(b))}
                if r is None or r.get("router") != "ok":
                    rec.update(open=None, note="no row" if r is None else str(r.get("error", r.get("router")))[:60])
                else:
                    rec.update(open=round(rec["conn"] * (1 - r["T2"])), T0=r["T0"], T1=r["T1"], T2=r["T2"], T3=r["T3"],
                               wall_s=r["wall_s"], load1=r["load1"], load1_end=r["load1_end"],
                               loaded=max(r["load1"], r["load1_end"]) > LOAD_LIMIT)
                    lg = OUT / "routes" / b / ("%s%d" % (side, k)) / "wd/router.log"
                    try:
                        info = json.loads(lg.read_text().split("\n")[0])
                        rec["deleted"] = (info.get("legalize") or {}).get("deleted")
                        rec["floor_mm"] = info.get("mask_clearance_floor_mm")
                    except (OSError, ValueError):
                        pass
                rows.append(rec)
    cols = ["board", "side", "rep", "conn", "open_a", "open_b", "open", "T0", "T1", "T2", "T3", "deleted", "floor_mm",
            "wall_s", "load1", "load1_end", "loaded", "note"]
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    def mean(b, s):
        v = [r["open"] for r in rows if r["board"] == b and r["side"] == s and r.get("open") is not None and not r.get("loaded")]
        return sum(v) / len(v) if v else None

    per, G, left_out = {}, 0.0, []
    for b in boards:
        mo, mn = mean(b, "off"), mean(b, "on")
        if mo is None or mn is None:
            left_out.append(b)
            continue
        per[b] = (mo - mn) / int(st[b]["conn"]) / 35
        G += per[b]
    t_extra = []
    for b in per:
        on = [r for r in rows if r["board"] == b and r["side"] == "on" and r.get("open") is not None]
        off = [r for r in rows if r["board"] == b and r["side"] == "off" and r.get("open") is not None]
        off_fail = any((r["T0"] is False) or (r["T1"] or 0) > 0 for r in off)
        if any(((r["T0"] is False) or (r["T1"] or 0) > 0) for r in on) and not off_fail:
            t_extra.append(b)
    if not per:
        word = "NO-REACH" if not boards else "NOT-MASK"
    else:
        word = "MASK-KEEPS" if G >= 0.010 and not t_extra else "NOT-MASK"
    both_worse = [b for b in per if all(r["open"] > max(o["open"] for o in rows if o["board"] == b and o["side"] == "off"
                                                        and o.get("open") is not None)
                                        for r in rows if r["board"] == b and r["side"] == "on" and r.get("open") is not None)]
    summ = {"informational": True, "word": word, "G": round(G, 6), "routed_boards": list(per), "left_out": left_out,
            "per_board_G": {b: round(v, 6) for b, v in per.items()},
            "G_leave_one_out": {b: round(G - v, 6) for b, v in per.items()},
            "mean_open": {b: [mean(b, "off"), mean(b, "on")] for b in per},
            "on_T0_T1_fail_only_on": t_extra, "both_on_worse_than_both_off": both_worse}
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ)[:1800])


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "check":
        boards, st = cond_boards()
        b = min(boards, key=lambda x: int(st[x]["conn"]))
        run_jobs([(b, "off", 0)])
        r = json.load(open(OUT / "routes" / b / "off0/row.json"))
        o = round(int(st[b]["conn"]) * (1 - r["T2"])) if r.get("T2") is not None else None
        res = {"board": b, "open_off": o, "open_a": int(st[b]["open_a"]), "open_b": int(st[b]["open_b"])}
        res["ok"] = o is not None and abs(o - int(st[b]["open_a"])) <= 10 and abs(o - int(st[b]["open_b"])) <= 10
        (OUT / "check.json").write_text(json.dumps(res))
        print(json.dumps(res))
    elif c == "wave":
        k = int(sys.argv[2])
        bs, _ = cond_boards()
        run_jobs([(b, s, k) for b in bs for s in ("off", "on")])
    elif c == "_one":
        one(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    elif c == "score":
        score()
