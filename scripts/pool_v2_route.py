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


def classify(row):
    """Class from an e2e row (None = no row). First that fits."""
    if row is None:
        return "NOT RUN"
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


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def boards():
    with open(POOL / "table.tsv") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["class"] == "CAN BE CLEAN"]
    rows.sort(key=lambda r: (int(r["connections"]), r["board"]))
    return rows


def init():
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / "boards.txt"
    if f.exists():
        return
    with open(f, "w") as o:
        for r in boards():
            o.write(r["board"] + "\t" + r["connections"] + "\t"
                    + sha(POOL / r["board"] / "placed.kicad_pcb") + "\n")


def run_one(b):
    d = OUT / b
    rj = d / "row.json"
    if rj.exists():
        return b
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        p = subprocess.run(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "eval.e2e",
                            str(PL / b / "input.kicad_pcb"), str(PL / b / "fixed.json"),
                            str(POOL / b / "placed.kicad_pcb"), str(d / "wd")],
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


def main():
    cmd = sys.argv[1]
    init()
    if cmd == "run":
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(run_one, sys.argv[2:]))
    elif cmd == "list":
        print(" ".join(l.split("\t")[0] for l in (OUT / "boards.txt").read_text().splitlines()))
    elif cmd == "table":
        table()


if __name__ == "__main__":
    main()
