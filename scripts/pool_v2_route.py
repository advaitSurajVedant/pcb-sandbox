"""Route placement-v4's CAN BE CLEAN pool boards through eval.e2e, once each (pcb-5i8m). Informational."""
import csv
import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POOL = ROOT / "runs/builder/pool-v2"
PL = ROOT / "runs/builder/pl"
OUT = ROOT / "runs/builder/pool-v2-route"
CPUS = "8-15,24-31"


GRID = ROOT / "runs/builder/pool-v2-grid"
SIDES = {"v4": OUT, "v4b": ROOT / "runs/builder/pool-v2-route-b", "grid": GRID}
CANDS = ROOT / "runs/builder/pool-v2-cands/table.tsv"
SET = None


def use_set(name):
    """--set b6 (pcb-i2xa): the 6 rule-B-only boards. Every output goes under runs/builder/pool-v2-b6/."""
    global OUT, GRID, SIDES, SET
    if name != "b6":
        raise SystemExit("unknown set " + name)
    SET = name
    OUT = ROOT / "runs/builder/pool-v2-b6"
    GRID = OUT / "grid"
    SIDES = {"v4": OUT / "v4", "v4b": OUT / "v4b", "grid": GRID}


def classify(row, grid_status=None):
    """Class from an e2e row (None = no row). First that fits.
    grid_status (side grid only): not "ok" -> NO PLACEMENT; a row with P0_ok false and no error -> P0 FAIL."""
    if grid_status is not None and grid_status != "ok":
        return "NO PLACEMENT"
    if row is None:
        return "NOT RUN"
    if grid_status is not None and not row.get("error") and row.get("P0_ok") is False:
        return "P0 FAIL"
    if row.get("error") or row.get("P0_ok") is not True or row.get("router") != "ok":
        return "FAILED"
    if row.get("clean") is True:
        return "CLEAN"
    t2 = row.get("T2")
    if t2 is None:
        return "FAILED"
    if t2 < 1:
        return "OPEN"
    return "COMPLETE NOT CLEAN"


ROUTED = ("CLEAN", "OPEN", "COMPLETE NOT CLEAN")


def band(t2_a, t2_b):
    return (min(t2_a, t2_b), max(t2_a, t2_b))


def aa_moved(class_a, class_b, t2_a, t2_b):
    """The two v4 runs differ in class, or in T2 by .02 or more."""
    return class_a != class_b or abs(t2_a - t2_b) >= 0.02 - 1e-12


def grid_moved(class_g, t2_g, class_a, class_b, t2_a, t2_b):
    """(moved, direction). Only where grid has a routed row; grid's class differs from BOTH v4 classes, or its T2
    is outside the band by more than .02."""
    if class_g not in ROUTED:
        return False, ""
    lo, hi = band(t2_a, t2_b)
    below, above = t2_g < lo - 0.02 + 1e-12, t2_g > hi + 0.02 - 1e-12
    if below or above:
        return True, "worse" if below else "better"
    if class_g != class_a and class_g != class_b:
        return True, "worse" if t2_g < lo else ("better" if t2_g > hi else "")
    return False, ""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def boards():
    with open(POOL / "table.tsv") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["class"] == "CAN BE CLEAN"]
    rows.sort(key=lambda r: (int(r["connections"]), r["board"]))
    return rows


def b6_boards():
    """Rule B, not rule A, kept by rule B (candidate table), sorted like boards()."""
    with open(CANDS) as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t")
                if r["rule_B"] == "yes" and r["rule_A"] == "no" and r["kept_B"] == "yes"]
    rows.sort(key=lambda r: (int(r["connections"]), r["board"]))
    return rows


def b6_init():
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / "boards.txt"
    if f.exists():
        return
    with open(f, "w") as o:
        for r in b6_boards():
            o.write(r["board"] + "\t" + r["connections"] + "\t"
                    + sha(POOL / r["board"] / "placed.kicad_pcb") + "\n")


def init():
    if SET == "b6":
        return  # boards.txt is written by the explicit b6init command only
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / "boards.txt"
    if f.exists():
        return
    with open(f, "w") as o:
        for r in boards():
            o.write(r["board"] + "\t" + r["connections"] + "\t"
                    + sha(POOL / r["board"] / "placed.kicad_pcb") + "\n")


def placed_of(side, b):
    return POOL / b / "placed.kicad_pcb" if side != "grid" else GRID / b / "place" / "placed.kicad_pcb"


def grid_pack_all():
    """Side grid, step 1: grid packing for every board, no routing. Resumable."""
    sys.path.insert(0, str(ROOT))
    from eval.place_suite import grid_place
    for l in (OUT / "boards.txt").read_text().splitlines():
        b = l.split("\t")[0]
        d = GRID / b
        res = d / "pack.json"
        if res.exists():
            continue
        d.mkdir(parents=True, exist_ok=True)
        r = grid_place(PL / b, d)
        res.write_text(json.dumps({"status": r["status"], "wall_s": r["wall_s"]}))


def grid_status(b):
    f = GRID / b / "pack.json"
    return json.loads(f.read_text())["status"] if f.exists() else None


def run_one(b, side="v4"):
    out = SIDES[side]
    d = out / b
    rj = d / "row.json"
    if rj.exists():
        return b
    if side == "grid" and grid_status(b) != "ok":
        return b
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "eval.e2e",
                            str(PL / b / "input.kicad_pcb"), str(PL / b / "fixed.json"),
                            str(placed_of(side, b)), str(d / "wd")],
                           cwd=ROOT, capture_output=True, text=True, timeout=540)
        try:
            row = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            row = {"error": (p.stderr or p.stdout)[-300:]}
    except subprocess.TimeoutExpired:
        (d / "cut").write_text(str(time.time() - t0))
        return b
    row["wall_s"] = round(time.time() - t0, 1)
    rj.write_text(json.dumps(row))
    return b


def check():
    """Item 0: placed boards still have boards.txt's sha256; run-1 rows exist."""
    ids = [l.split("\t") for l in (OUT / "boards.txt").read_text().splitlines()]
    ok_sha = sum(sha(POOL / b / "placed.kicad_pcb") == h for b, _, h in ids)
    rows = sum((SIDES["v4"] / b / "row.json").exists() for b, _, _ in ids)
    print(json.dumps({"n": len(ids), "sha_ok": ok_sha, "run1_rows": rows}))


def project_check(b):
    inp, pl = PL / b / "input.kicad_pro", placed_of("grid", b).with_suffix(".kicad_pro")
    print(json.dumps({"board": b, "input_pro": inp.exists(), "placed_pro": pl.exists(),
                      "byte_equal": inp.exists() and pl.exists() and inp.read_bytes() == pl.read_bytes()}))


def load(side, b):
    rj = SIDES[side] / b / "row.json"
    return json.loads(rj.read_text()) if rj.exists() else None


def table_grid():
    ids = [l.split("\t") for l in (OUT / "boards.txt").read_text().splitlines()]
    ref = {r["board"]: r for r in boards()}
    out, cnt = [], {"v4": {}, "v4b": {}, "grid": {}}
    t2m = {"v4": [], "v4b": [], "grid": []}
    aa = gm = worse = better = t5 = {}
    aa_n = gm_n = worse_n = better_n = open_again = open_run1 = 0
    t5n = {"v4": 0, "v4b": 0, "grid": 0}
    for b, conn, h in ids:
        rows = {s: load(s, b) for s in SIDES}
        gs = grid_status(b)
        cl = {"v4": classify(rows["v4"]), "v4b": classify(rows["v4b"]),
              "grid": classify(rows["grid"], gs if gs is not None else "not packed")}
        for s in SIDES:
            cnt[s][cl[s]] = cnt[s].get(cl[s], 0) + 1
            r = rows[s] or {}
            if (r.get("T5_runtime_s") or 0) >= 250:
                t5n[s] += 1
        t2 = {s: (rows[s] or {}).get("T2") for s in SIDES}
        a = m = None
        d = ""
        if cl["v4"] != "NOT RUN" and cl["v4b"] != "NOT RUN" and t2["v4"] is not None and t2["v4b"] is not None:
            a = aa_moved(cl["v4"], cl["v4b"], t2["v4"], t2["v4b"])
            aa_n += a
            if cl["grid"] in ROUTED and t2["grid"] is not None:
                m, d = grid_moved(cl["grid"], t2["grid"], cl["v4"], cl["v4b"], t2["v4"], t2["v4b"])
                gm_n += m
                worse_n += d == "worse" and m
                better_n += d == "better" and m
            if all(t2[s] is not None for s in SIDES):
                for s in SIDES:
                    t2m[s].append(t2[s])
        if cl["v4"] == "OPEN":
            open_run1 += 1
            open_again += cl["v4b"] == "OPEN"
        out.append([b, conn, ref[b]["ref_p0"], cl["v4"], cl["v4b"], cl["grid"], t2["v4"], t2["v4b"], t2["grid"]]
                   + [(rows[s] or {}).get("T5_runtime_s") for s in ("v4", "v4b", "grid")]
                   + [a, m, d, gs])
    with open(GRID / "table.tsv", "w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow("board connections ref_p0 class_v4 class_v4b class_grid T2_v4 T2_v4b T2_grid T5_v4 T5_v4b "
                   "T5_grid aa_moved grid_moved direction grid_pack_status".split())
        w.writerows(out)
    bad = lambda s: cnt[s].get("NOT RUN", 0) + cnt[s].get("FAILED", 0)
    if bad("v4b") >= 8 or bad("grid") >= 8:
        word = "NOT DECIDED"
    elif gm_n >= 8 and gm_n >= aa_n + 6:
        word = "SEPARATES"
    elif gm_n <= aa_n + 2:
        word = "DOES NOT SEPARATE"
    else:
        word = "WEAK"

    def mean(x):
        return round(sum(x) / len(x), 6) if x else None
    s = {"reading": word, "informational": True, "n": len(ids), "per_class": cnt, "aa_moved": aa_n,
         "grid_moved": gm_n, "grid_worse": worse_n, "grid_better": better_n,
         "no_placement": cnt["grid"].get("NO PLACEMENT", 0), "p0_fail": cnt["grid"].get("P0 FAIL", 0),
         "mean_T2_all3": {k: mean(v) for k, v in t2m.items()}, "n_all3": len(t2m["v4"]),
         "run1_open": open_run1, "open_again_v4b": open_again, "t5_ge_250": t5n}
    (GRID / "summary.json").write_text(json.dumps(s))
    print(json.dumps(s))


def table():
    ids = [l.split("\t") for l in (OUT / "boards.txt").read_text().splitlines()]
    ref = {r["board"]: r for r in boards()}
    out, cnt, t2s, t2r = [], {}, [], []
    for b, conn, h in ids:
        rj = OUT / b / "row.json"
        row = json.loads(rj.read_text()) if rj.exists() else None
        c = classify(row)
        cnt[c] = cnt.get(c, 0) + 1
        r = row or {}
        if r.get("T2") is not None and c != "FAILED":
            t2s.append(r["T2"])
            if ref[b]["ref_p0"] == "yes":
                t2r.append(r["T2"])
        wall = r.get("wall_s") or ("cut" if (OUT / b / "cut").exists() else "")
        out.append([b, conn, ref[b]["ref_p0"], ref[b]["place_v1_filter"], h, c, r.get("T0"), r.get("T1"),
                    r.get("T2"), r.get("T3"), json.dumps(r.get("flags")),
                    json.dumps((r.get("t3_kinds") or {}).get("by_type")), r.get("T5_runtime_s"), wall])
    with open(OUT / "table.tsv", "w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow("board connections ref_p0 place_v1_filter sha256 class T0 T1 T2 T3 flags drc_types "
                   "T5_runtime_s wall_s".split())
        w.writerows(out)

    def m(x):
        return round(sum(x) / len(x), 6) if x else None
    s = {"n": len(ids), "per_class": cnt, "mean_T2_all": m(t2s), "n_T2": len(t2s),
         "mean_T2_ref_p0_yes": m(t2r), "n_ref_p0_yes": len(t2r)}
    (OUT / "summary.json").write_text(json.dumps(s))
    print(json.dumps(s))


def table_b6():
    """pcb-i2xa: table.tsv and summary.json of the 6 boards, from the 3 sides' rows. Informational, no verdict word."""
    ids = [l.split("\t") for l in (OUT / "boards.txt").read_text().splitlines()]
    cand = {r["board"]: r for r in b6_boards()}
    cols = ["board", "connections", "placement_types", "grid_pack_status"]
    for s in ("v4", "v4b", "grid"):
        cols += [f"{s}_{k}" for k in ("p0", "class", "T2", "open_conn", "drc_items", "T5_runtime_s", "wall_s")]
    cols += ["aa_moved", "grid_moved", "direction"]
    out, cnt = [], {"v4": {}, "v4b": {}, "grid": {}}
    aa_n = gm_n = ok_n = nofit_n = not_run = t5 = 0
    for b, conn, _ in ids:
        gs = grid_status(b)
        rows = {s: load(s, b) for s in SIDES}
        cl = {"v4": classify(rows["v4"]), "v4b": classify(rows["v4b"]),
              "grid": classify(rows["grid"], gs if gs is not None else "not packed")}
        line = [b, conn, cand[b]["placement_types"], gs if gs is not None else "not run"]
        for s in ("v4", "v4b", "grid"):
            r = rows[s] or {}
            cnt[s][cl[s]] = cnt[s].get(cl[s], 0) + 1
            t2 = r.get("T2")
            op = round((1 - t2) * int(conn)) if t2 is not None else ""
            wall = r.get("wall_s") or ("cut" if (SIDES[s] / b / "cut").exists() else "")
            line += [r.get("P0_ok"), cl[s], t2, op, r.get("T3"), r.get("T5_runtime_s"), wall]
            t5 += (r.get("T5_runtime_s") or 0) >= 250
            not_run += cl[s] == "NOT RUN"
        a = m = None
        d = ""
        t = {s: (rows[s] or {}).get("T2") for s in SIDES}
        if t["v4"] is not None and t["v4b"] is not None:
            a = aa_moved(cl["v4"], cl["v4b"], t["v4"], t["v4b"])
            aa_n += a
            if cl["grid"] in ROUTED and t["grid"] is not None:
                m, d = grid_moved(cl["grid"], t["grid"], cl["v4"], cl["v4b"], t["v4"], t["v4b"])
                gm_n += m
        ok_n += gs == "ok"
        nofit_n += gs is not None and gs != "ok"
        out.append(line + [a, m, d])
    with open(OUT / "table.tsv", "w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        w.writerows(out)
    s = {"informational": True, "n": len(ids), "per_class": cnt, "aa_moved": aa_n, "grid_moved": gm_n,
         "grid_pack_ok": ok_n, "grid_pack_nofit": nofit_n, "grid_pack_not_run": len(ids) - ok_n - nofit_n,
         "rule_B_grid_pack_ok": 23 + ok_n, "rule_B_grid_pack_nofit": 7 + nofit_n,
         "not_run_cells": not_run, "t5_ge_250_rows": t5}
    (OUT / "summary.json").write_text(json.dumps(s))
    print(json.dumps(s))


def main():
    args = sys.argv[1:]
    side = "v4"
    if "--set" in args:
        i = args.index("--set")
        use_set(args[i + 1])
        del args[i:i + 2]
    if "--side" in args:
        i = args.index("--side")
        side = args[i + 1]
        del args[i:i + 2]
    cmd = args[0]
    init()
    if cmd == "run":
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(lambda b: run_one(b, side), args[1:]))
    elif cmd == "list":
        print(" ".join(l.split("\t")[0] for l in (OUT / "boards.txt").read_text().splitlines()))
    elif cmd == "table":
        table_grid() if side == "grid" else table()
    elif cmd == "pack":
        grid_pack_all()
    elif cmd == "b6init":
        b6_init()
    elif cmd == "b6table":
        table_b6()
    elif cmd == "check":
        check()
    elif cmd == "project":
        project_check(args[1])


if __name__ == "__main__":
    main()
