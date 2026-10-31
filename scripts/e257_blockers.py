"""E257 step 5 part A: for each follower whose hop chain fails with only itself stripped, retry with more copper removed:
followers = all followers of its bundle stripped; leader = + leader; other nets = all tracks/vias of every net stripped
(pads + edge remain). First variant that succeeds names the blocker.
usage: uv run python scripts/e257_blockers.py <board> -> runs/builder/e257/s5a_<board>.json"""
import json, sys, time
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e257_replace as er  # noqa
mf, ap = er.mf, er.ap


def chain(F, j, k, pa, pb, w):
    ordered = er.order_runs(j["runs"], j["fa"], j["fb"])
    cur = ("pad", pa)
    for li, (layer, pts) in enumerate(ordered):
        nxt = ("pt", layer, pts[0][0], pts[0][1])
        here = (cur[1][0], cur[1][1]) if cur[0] == "pad" else (cur[2], cur[3])
        if er.dist(here, pts[0]) > 0.05 or cur[0] == "pad":
            if er.hop(F, k, w, cur, nxt, "", None) is None:
                return "pin->run" if li == 0 else "run->run"
        cur = ("pt", layer, pts[-1][0], pts[-1][1])
    if er.hop(F, k, w, cur, ("pad", pb), "", None) is None:
        return "run->pin"
    return None


def main(name):
    t0 = time.time()
    P = er.plan(name)
    b, jobs = P["b"], P["jobs"]
    sb = ap._segs_by_net(b)
    name2i = {n: i for i, n in enumerate(b["nets"]) if n}
    allnets = set(name2i.values())
    tmp = er.OUT / (name + "_a.kicad_pcb")
    out = Counter()
    rows = []
    for j in jobs:
        fn, w = j["fn"], round(j["w"], 3)
        lens = {n: sum(((s[2] - s[0]) ** 2 + (s[3] - s[1]) ** 2) ** .5 for s in sb.get(n, [])) for n in j["nets"]}
        lead = name2i[max(lens, key=lens.get)]
        fols = {name2i[n] for n in j["nets"]} - {lead}
        variants = [("self", {fn}), ("followers", fols | {fn}), ("leader", fols | {lead, fn}), ("other nets", allnets)]
        res, first = "pass", ""
        for vn, drop in variants:
            er.emit(P["rt"], tmp, drop, [])
            F = mf.Finisher(tmp, P["inp"])
            k = F.idx[b["nets"][fn]]
            pa = ap._pad_at(F.pads_of.get(k, ()), *j["fa"])
            pb = ap._pad_at(F.pads_of.get(k, ()), *j["fb"])
            if pa is None or pb is None:
                res = "pin not found"
                break
            F.grid(w)
            kind = chain(F, j, k, pa, pb, w)
            if kind is None:
                res = "pass" if vn == "self" else "ok after stripping " + vn
                break
            if vn == "self":
                first = kind
            res = "still fails (pads/edge/pin clearance): " + first
        out[res] += 1
        rows.append(dict(fol=j["fol"], bi=j["bi"], k=j["k"], first=first, res=res))
    d = dict(board=name, followers=len(jobs), counts=dict(out), rows=rows, s=round(time.time() - t0))
    (er.OUT / ("s5a_" + name + ".json")).write_text(json.dumps(d))
    print(json.dumps(dict(board=name, followers=len(jobs), counts=dict(out), s=d["s"])))


if __name__ == "__main__":
    main(sys.argv[1])
