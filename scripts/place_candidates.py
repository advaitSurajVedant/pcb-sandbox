"""List place-v1 candidates: pcb-512 step 1 filter. Prints a one-line JSON summary; details to the out file.

Filter: screen.jsonl input_errors == 0, 20..300 footprints (pool.jsonl fp), 2 or 4 layers, pool dup == 0,
not in zero_uuid.json with zero_uuid > 0, not in smoke-v1.
"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
C = R / "runs/builder/c6x"


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def main(out):
    screen = {r["board"]: r for r in jl(C / "screen.jsonl")}
    pool = {r["board"]: r for r in jl(C / "pool.jsonl")}
    zero = {r["board"]: r for r in json.load(open(C / "zero_uuid.json"))}
    dev = set()
    for m in ("dev-v2", "dev-v1"):
        p = R / "data/manifests" / f"{m}.json"
        if p.exists():
            dev |= {i.split("__", 1)[-1] for i in json.load(open(p))["ids"]}
    smoke = set()
    p = R / "data/manifests/smoke-v1.json"
    if p.exists():
        smoke = {i.split("__", 1)[-1] for i in json.load(open(p))["ids"]}
    cands, drop = [], {"input_errors": 0, "fp": 0, "layers": 0, "not_in_pool": 0, "dup": 0, "zero_uuid": 0, "smoke": 0}
    for b, s in screen.items():
        if s["input_errors"] != 0:
            drop["input_errors"] += 1
        elif s["layers"] not in (2, 4):
            drop["layers"] += 1
        elif b not in pool:
            drop["not_in_pool"] += 1
        elif not 20 <= pool[b]["fp"] <= 300:
            drop["fp"] += 1
        elif pool[b]["dup"] != 0:
            drop["dup"] += 1
        elif zero.get(b, {}).get("zero_uuid", 0) > 0:
            drop["zero_uuid"] += 1
        elif b in smoke:
            drop["smoke"] += 1
        else:
            cands.append({"board": b, "author": s["author_repo"], "fp": pool[b]["fp"], "layers": s["layers"],
                          "in_dev": b in dev})
    json.dump({"candidates": cands, "dropped": drop}, open(out, "w"), indent=0)
    print(json.dumps({"n": len(cands), "not_in_dev": sum(not c["in_dev"] for c in cands),
                      "authors": len({c["author"] for c in cands}), "dropped": drop}))


if __name__ == "__main__":
    main(sys.argv[1])
