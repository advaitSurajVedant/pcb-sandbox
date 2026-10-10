"""pcb-512 step 5: select place-v1 boards and write data/boards/placement + manifests.

usage: place_v1_build.py select | write. Prints one JSON summary line; details to files.
"""
import hashlib
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
PL = R / "runs/builder/pl"
OUT = R / "data/boards/placement"
FILES = ["input.kicad_pcb", "input.kicad_pro", "reference.kicad_pcb", "reference.kicad_pro", "fixed.json"]


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


cands = {c["board"]: c for c in json.load(open(R / "runs/builder/place_cands.json"))["candidates"]}
p0 = {r["board"]: r for r in jl(PL / "p0_vs_drc.jsonl")}
t0 = {r["board"]: r for r in jl(PL / "t0_canon.jsonl")}
p0c = {r["board"]: r for r in jl(PL / "p0.jsonl")}
route = {r["board"]: r for r in jl(PL / "route.jsonl")}
# pcb-bqd: place_p0 is the own-frame reading of ADR-0007 now (p0.jsonl rerun); the reserve boards were screened by
# scripts/place_reserve.py (Referee P0 check, v19 route of the canonical reference), their rows join t0 and route.
for r in jl(PL / "reserve_route.jsonl"):
    t0[r["board"]] = {"board": r["board"], "T0": r["T0"], "T1": r["T1"], "T2": r["T2"]}
    route[r["board"]] = r
MIN_FREE = 3  # a board with fewer free parts is no placement task (pcb-bqd)


def nfree(b):
    return cands[b]["fp"] - len(json.load(open(PL / b / "fixed.json"))["fixed"])


def select():
    sel = [b for b in sorted(cands) if b in t0 and p0c[b]["pass"] and p0[b]["kicad_free_overlaps"] == 0
           and t0[b]["T0"] and t0[b]["T1"] == 0 and t0[b]["T2"] == 1.0 and nfree(b) >= MIN_FREE]
    # one board per source repository (the manifest's `repository` field), kept by more footprints
    byrepo = {}
    for b in sel:
        byrepo.setdefault(cands[b]["author"], []).append(b)
    drops = []
    for repo, bs in byrepo.items():
        if len(bs) > 1:
            keep = max(bs, key=lambda x: (cands[x]["fp"], x))
            drops += [x for x in bs if x != keep]
            print("MULTI", repo, [(x, cands[x]["fp"]) for x in bs], "keep", keep)
    sel = [b for b in sel if b not in drops]
    return sel, drops


def write(sel, drops):
    dev = {}
    for m in ("dev-v2", "dev-v1"):
        if not (R / "data/manifests" / f"{m}.json").exists():
            continue  # dev-v1 manifest file is not in the repository
        d = json.load(open(R / "data/manifests" / f"{m}.json"))
        for i in d["ids"]:
            dev.setdefault(i.split("__", 1)[-1], []).append(m)
    dev_authors = {}
    mj = {}
    for x in jl(R / "data/manifest.jsonl"):
        mj[x["id"].split("__", 1)[-1]] = x
    for b, ms in dev.items():
        if b in mj:
            dev_authors.setdefault(mj[b].get("author_repo"), set()).update(ms)
    boards, sums = [], []
    OUT.mkdir(parents=True, exist_ok=True)
    for b in sel:
        d = OUT / b
        d.mkdir(exist_ok=True)
        for f in FILES:
            shutil.copyfile(PL / b / f, d / f)
            sums.append(f"{hashlib.sha256((d / f).read_bytes()).hexdigest()}  {b}/{f}")
        fx = json.load(open(d / "fixed.json"))["fixed"]
        nfix = len(fx)
        c = cands[b]
        boards.append({"id": b, "repository": c["author"], "author": c["author"].rstrip("/").split("/")[-2],
                       "footprints": c["fp"], "fixed": nfix, "free": c["fp"] - nfix, "copper_layers": c["layers"],
                       "in_dev": dev.get(b, []), "author_in_dev": sorted(dev_authors.get(c["author"], [])),
                       "screen_route_wall_s": route[b]["wall_s"]})
    (R / "data/manifests/place-v1.SHA256SUMS").write_text("\n".join(sums) + "\n")
    reasons = Counter()
    for b in cands:
        if b in sel:
            continue
        if b in drops:
            reasons["same-repo duplicate"] += 1
        elif not p0c[b]["pass"]:
            reasons["place_p0 fail"] += 1
        elif p0[b]["kicad_free_overlaps"] != 0:
            reasons["kicad free-part overlap"] += 1
        elif b not in t0:
            reasons["not routed"] += 1
        elif not t0[b]["T0"]:
            reasons["T0 false"] += 1
        elif t0[b]["T1"] != 0:
            reasons["T1 nonzero"] += 1
        elif t0[b]["T2"] == 1.0 and nfree(b) < MIN_FREE:
            reasons["free parts under 3"] += 1
        else:
            reasons["T2 below 1"] += 1
    man = {"name": "place-v1", "ids": sel, "count": len(sel),
           "rule": "place_p0 pass AND 0 KiCad free-part courtyards_overlap AND T0 true (canonical reference vs routed) "
                   "AND T1 0 AND T2 1.0 under the screening router AND at least 3 free parts; one board per source repository "
                   "(the repository field) kept by more footprints; place_p0 reads ADR-0007 (pads' box in the part's own frame)",
           "screening_router": {"name": "fr-keepout v19", "commit": "6263c98", "budget_s_per_board": 300,
                                "note": "informational"},
           "candidates": len(cands),
           "filter_counts": {"input_errors": 487, "footprint_range": 98, "not_in_pool": 169, "dup_uuid": 55,
                             "candidates": len(cands), **dict(reasons), "same_repo_drops": len(drops),
                             "selected": len(sel)},
           "boards": boards}
    json.dump(man, open(R / "data/manifests/place-v1.json", "w"), indent=1)
    sys.path.insert(0, str(R / "scripts"))
    from manifest_placement_keys import index, keys_for  # license, routable_nets: pcbench index (pcb-aqg)
    idx = index()
    old = {x["id"] for x in jl(R / "data/manifest.jsonl")}
    with open(R / "data/manifest.jsonl", "a") as f:
        for bd in boards:
            i = "placement__" + bd["id"]
            if i in old:
                continue
            f.write(json.dumps({"id": i, "source_url": bd["repository"], "kicad_version": "9.0",
                                "sha256_input": hashlib.sha256((OUT / bd["id"] / "input.kicad_pcb").read_bytes()).hexdigest(),
                                "copper_layers": bd["copper_layers"], "level": "place-v1", "family": "placement",
                                "author_repo": bd["repository"], "role": "informative",
                                "note": "place-v1 placement input; reference is the human placement",
                                **keys_for(i, idx)}) + "\n")
    print(json.dumps({"written": len(sel), "reasons": dict(reasons)}))


if __name__ == "__main__":
    sel, drops = select()
    print(json.dumps({"selected": len(sel), "drops": len(drops)}))
    if sys.argv[1:] == ["write"]:
        write(sel, set(drops))
