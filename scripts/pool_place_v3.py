"""pcb-yf8: placement-v3 on pool candidates outside place-v1; no routing. Informational.
usage: python3 scripts/pool_place_v3.py list|run|check   -> runs/builder/placement-v3-pool/{boards,rows}.jsonl
run is resumable (skips boards with res.json)."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
PL = R / "runs/builder/pl"
O = R / "runs/builder/placement-v3-pool"
CPUS = "8-15,24-31"


def boards():
    m = set(json.load(open(R / "data/manifests/place-v1.json"))["ids"])
    ref = {}
    for x in open(R / "runs/referee/p0cal/p0cal.jsonl"):
        d = json.loads(x)
        ref[d["board"]] = bool(d["passed"])
    out = []
    for b in sorted(os.listdir(PL)):
        if b in m or b == "t1":
            continue
        if not ((PL / b / "input.kicad_pcb").exists() and (PL / b / "fixed.json").exists()):
            continue
        out.append({"board": b, "ref_p0": ref.get(b)})
    return out


def place(b):
    d = O / b
    d.mkdir(exist_ok=True)
    res = d / "res.json"
    if res.exists():
        return json.load(open(res))
    cmd = ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.place.placer", str(PL / b / "input.kicad_pcb"),
           str(PL / b / "fixed.json"), str(d / "placed.kicad_pcb"), "--budget-s", "300", "--channel", "1"]
    t = time.time()
    r = {"placed": False, "placer_s": None, "free_parts": None, "input_error": None}
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=R)
        r["placer_s"] = round(time.time() - t, 1)
        ln = [x for x in p.stdout.splitlines() if x.startswith("{")]
        s = json.loads(ln[-1]) if ln else {}
        r["placed"] = bool(s.get("ok")) and (d / "placed.kicad_pcb").exists()
        r["free_parts"] = s.get("free")
        if not r["placed"]:
            r["input_error"] = str(s.get("error") or p.stderr[-200:] or "exit %s" % p.returncode)[:200]
    except subprocess.TimeoutExpired:
        r["placed"] = "timeout"
        r["placer_s"] = 120.0
    json.dump(r, open(res, "w"))
    return r


def p0(b):
    d = O / b
    p = subprocess.run(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "eval.placement", str(PL / b / "input.kicad_pcb"),
                        str(d / "placed.kicad_pcb"), str(PL / b / "fixed.json")], capture_output=True, text=True, cwd=R,
                       timeout=600)
    ln = [x for x in p.stdout.splitlines() if x.startswith("{")]
    return json.loads(ln[-1]) if ln else {"P0_ok": False, "reasons": ["noout: " + p.stderr[-150:]]}


def check_one(x):
    b = x["board"]
    r = json.load(open(O / b / "res.json"))
    row = {"board": b, "ref_p0": x["ref_p0"], **r, "p0_ok": None, "p0_reason": None, "pad_conflicts": None}
    if r["placed"] is True:
        d = p0(b)
        row["p0_ok"] = bool(d.get("P0_ok"))
        rs = d.get("reasons") or []
        row["p0_reason"] = rs[0] if rs else None
    return row


if __name__ == "__main__":
    O.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    bs = boards()
    if cmd == "list":
        open(O / "boards.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in bs))
        print(len(bs), sum(1 for x in bs if x["ref_p0"]), sum(1 for x in bs if x["ref_p0"] is None))
    elif cmd == "run":
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(lambda x: place(x["board"]), bs))
        print("done", sum(1 for x in bs if (O / x["board"] / "res.json").exists()))
    elif cmd == "check":
        with ThreadPoolExecutor(8) as ex:
            rows = list(ex.map(check_one, bs))
        open(O / "rows.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in rows))
        print(len(rows))
