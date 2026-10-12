"""pcb-jm6r: write place-v2's 36 boards (rule B) by the frozen conversion. Prints one JSON summary line.
usage: place_v2_build.py probe | build | repeat | table | p0 | manifest
Source of each unrouted board: ~/pcb-data/pcbench/<id>/unrouted.kicad_pcb (as scripts/place_convert_all.py read it,
ids from data/manifests/place-v2-candidates.json .ids_B). Work folders: runs/builder/place-v2-build/{work,work2}/<id>.
Run under taskset -c 8-15,24-31 (the caller)."""
import hashlib
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
B = R / "runs/builder/place-v2-build"
PL = R / "runs/builder/pl"
OUT = R / "data/boards/placement"
POOL = Path.home() / "pcb-data/pcbench"
FILES = ["input.kicad_pcb", "input.kicad_pro", "reference.kicad_pcb", "reference.kicad_pro", "fixed.json"]
CAND = json.load(open(R / "data/manifests/place-v2-candidates.json"))
IDS = CAND["ids_B"]
BY = {b["id"]: b for b in CAND["boards"]}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def conv(i, work):
    from eval import holdout_place as HP
    from eval import place_v1_make_input as M
    d = work / i
    if d.exists():
        shutil.rmtree(d)
    t = time.time()
    src = POOL / i / "unrouted.kicad_pcb"
    s = M.convert(src, d)
    HP.finish(src, d)
    return {"id": i, "s": round(time.time() - t, 1), "summary": {k: v for k, v in s.items() if isinstance(v, (int, str))}}


def run_all(ids, work):
    def f(i):
        try:
            return conv(i, work)
        except Exception as e:  # noqa: BLE001
            return {"id": i, "error": str(e)[:300]}
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(f, ids))


def main():
    import os
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))  # = taskset -c 8-15,24-31, children inherit
    cmd = sys.argv[1]
    if cmd == "probe":
        miss = [i for i in IDS if not (POOL / i / "unrouted.kicad_pcb").exists()]
        r = conv(IDS[0], B / "work-probe") if not miss else None
        print(json.dumps({"missing": miss, "probe": r}))
    elif cmd == "build":
        clash = [i for i in IDS if (OUT / i).exists()]
        if clash:
            print(json.dumps({"refused": clash}))
            return
        rows = run_all(IDS, B / "work")
        json.dump(rows, open(B / "build.json", "w"), indent=1)
        err = [r for r in rows if "error" in r]
        if not err:
            for i in IDS:
                (OUT / i).mkdir()
                for f in FILES:
                    shutil.copyfile(B / "work" / i / f, OUT / i / f)
        print(json.dumps({"ok": len(rows) - len(err), "errors": [(r["id"], r["error"][:100]) for r in err]}))
    elif cmd == "repeat":
        rows = run_all(IDS[:2], B / "work2")
        res = {i: all(sha(B / "work" / i / f) == sha(B / "work2" / i / f) for f in FILES) for i in IDS[:2]}
        print(json.dumps({"repeat_equal": res, "errors": [r for r in rows if "error" in r]}))
    elif cmd == "table":
        bj = {r["id"]: r for r in json.load(open(B / "build.json"))}
        lines = ["\t".join(["id", "footprints", "fixed", "free", "cand_fixed", "cand_free", "counts_equal"]
                           + [f.split(".")[0] + "." + f.split(".")[1][:3] + "_sha12=eq_pl" if "." in f else f for f in FILES]
                           + ["convert_s", "error"])]
        diff = []
        for i in IDS:
            fx = json.load(open(OUT / i / "fixed.json"))
            nfix = len(fx["fixed"])
            nfree = len(fx["free"])
            c = BY[i]
            cols = []
            ne = False
            for f in FILES:
                h = sha(OUT / i / f)
                eq = (PL / i / f).exists() and sha(PL / i / f) == h
                cols.append(f"{h[:12]}={'yes' if eq else 'NO'}")
                if not eq and f in ("input.kicad_pcb", "reference.kicad_pcb", "fixed.json"):
                    ne = True
            if ne:
                diff.append(i)
            lines.append("\t".join(map(str, [i, nfix + nfree, nfix, nfree, c["fixed"], c["free"],
                                              nfix == c["fixed"] and nfree == c["free"]] + cols
                                    + [bj[i].get("s"), bj[i].get("error", "")])))
        (B / "table.tsv").write_text("\n".join(lines) + "\n")
        json.dump(diff, open(B / "differs.json", "w"))
        print(json.dumps({"differs_from_pl": diff, "count_mismatch": [l.split("\t")[0] for l in lines[1:] if l.split("\t")[6] != "True"]}))
    elif cmd == "p0":
        diff = json.load(open(B / "differs.json"))
        res = {}
        for i in diff:
            q = subprocess.run(["uv", "run", "python", "-m", "eval.placement", str(OUT / i / "input.kicad_pcb"),
                                str(R / "runs/builder/pool-v2" / i / "placed.kicad_pcb"), str(OUT / i / "fixed.json")],
                               capture_output=True, text=True, cwd=R, timeout=600)
            ln = [y for y in q.stdout.splitlines() if y.startswith("{")]
            r = json.loads(ln[-1]) if ln else {"P0_ok": None}
            row = json.load(open(R / "runs/builder/pool-v2" / i / "row.json"))
            res[i] = {"new_p0": r.get("P0_ok"), "stored_p0": row.get("p0")}
        json.dump(res, open(B / "p0_differs.json", "w"), indent=1)
        print(json.dumps(res)[:800])


if __name__ == "__main__":
    main()
