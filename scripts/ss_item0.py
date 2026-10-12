"""pcb-umd6 item 0: spread0 and spread3 placements of the 7 pool boards (place_search.place_with, no extra flag),
P0 by place_search.p0_ok, sha256 against I and S. Writes runs/builder/spread-screen/item0.json and waves.json.
usage: python3 scripts/ss_item0.py [place|plan]   (place = run placers then plan; plan = rewrite waves.json only)
"""
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from router.search import place_search as PS  # noqa: E402

OUT = ROOT / "runs/builder/spread-screen"
PL = ROOT / "runs/builder/pl"
SRC = json.load(open(ROOT / "runs/builder/margin8/item0.json"))["boards"]
SIDES = {"X0": 0.0, "X3": 3.0}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def one(b, s):
    d = OUT / b / (s + "-place")
    d.mkdir(parents=True, exist_ok=True)
    out = d / "placed.kicad_pcb"
    t0 = time.time()
    ok = PS.place_with(PL / b / "input.kicad_pcb", PL / b / "fixed.json", out, SIDES[s], d / "placer.log")
    e = {"placer_s": round(time.time() - t0, 1), "placer_ok": ok}
    if ok:
        e["path"] = str(out.relative_to(ROOT))
        e["sha"] = sha(out)
        e["P0_ok"] = PS.p0_ok(PL / b / "input.kicad_pcb", out, PL / b / "fixed.json")
        if not e["P0_ok"]:
            e["state"] = "OUT-P0"
        elif e["sha"] in (SRC[b]["I_sha"], SRC[b]["S_sha"]):
            e["state"] = "SAME"
        else:
            e["state"] = "LIVE"
    else:
        e["state"] = "OUT-PLACER"
    return b, s, e


def plan(res):
    live = [(b, s) for b in res["boards"] for s in SIDES if res["boards"][b][s]["state"] == "LIVE"]
    # 4 routes per wave; r1 and r2 of a side in different waves: first all r1, then all r2
    seq = [(b, s, r) for r in (1, 2) for b, s in live]
    waves = [seq[i:i + 4] for i in range(0, len(seq), 4)]
    return [[{"board": b, "side": s, "rep": r} for b, s, r in w] for w in waves]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "place"
    OUT.mkdir(parents=True, exist_ok=True)
    if mode == "place":
        res = {"setting": "spread0 = --spread 0, spread3 = --spread 3, --channel 1", "boards": {b: {} for b in SRC}}
        with ThreadPoolExecutor(max_workers=7) as ex:
            for s in SIDES:
                for b, s_, e in ex.map(lambda b: one(b, s), list(SRC)):
                    res["boards"][b][s_] = e
        for b in SRC:
            res["boards"][b].update({"I": SRC[b]["I"], "I_sha": SRC[b]["I_sha"], "S": SRC[b]["S"], "S_sha": SRC[b]["S_sha"]})
        json.dump(res, open(OUT / "item0.json", "w"), indent=1)
    res = json.load(open(OUT / "item0.json"))
    w = plan(res)
    json.dump(w, open(OUT / "waves.json", "w"), indent=1)
    live_boards = sorted({x["board"] for wv in w for x in wv})
    print(json.dumps({"states": {b[:12]: {s: res["boards"][b][s]["state"] for s in SIDES} for b in res["boards"]},
                      "boards_with_live_side": len(live_boards), "n_waves": len(w)}))


if __name__ == "__main__":
    main()
