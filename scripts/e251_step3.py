"""E251 step 3: chains of finisher arms on a board. Usage: e251_step3.py <board-stem> <chain e.g. A,A+M> <via|all> <outdir>
Each chain = arms in order; each stage runs on the board the previous stage kept, on the opens still open; batch DRC drop rounds per stage."""
import json, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router/learn/viaspot"))
import router.learn.viaspot.maze_finisher as MF  # noqa: E402

AD = ROOT / "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2"
ED = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"


def stage(routed, inp, opens, arm, out, bt0, before0, seed=0):
    from router.fr_keepout import last_pass
    t0 = time.time()
    out.mkdir(parents=True, exist_ok=True)
    F = MF.Finisher(routed, inp)
    sites = {}
    if arm in "MR":
        from router.learn.viaspot import finisher as FIN
        vo = [o for o in opens if o["class"] == "via"]
        ss = F.S.model_sites(routed, inp, vo) if arm == "M" else FIN.random_sites(routed, inp, vo, seed)
        for s in ss:
            sites[(s["net"], tuple(s["open_a"]), tuple(s["open_b"]))] = (s["x"], s["y"])
    txt = Path(routed).read_text()
    ids = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
    laid = []
    for o in sorted(opens, key=lambda o: o["length"]):
        site = None
        if arm in "MR":
            site = sites.get((o["net"], tuple(o["a"]), tuple(o["b"])))
            if site is None:
                continue
        try:
            res = F.lay(o, site)
        except Exception:  # noqa: BLE001
            res = None
        if not res:
            continue
        F.paint(F.idx[o["net"]], res["w"], res["segs"], res["vias"])
        ls, uu = MF.lines_for(F, ids, o["net"], res)
        laid.append({"o": o, "lines": ls, "uuids": uu})
    found = len(laid)
    keep = list(laid)
    cand = out / "cand.kicad_pcb"
    for rnd in range(3):
        MF.write(routed, cand, [x["lines"] for x in keep])
        after, report, bt1 = last_pass._score(cand, inp)
        new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
        bad = MF.bad_uuids(report)
        drop = [x for x in keep if any(u in bad for u in x["uuids"])]
        if (after[0] <= before0[0] and after[2] <= before0[2] and not new_types) or not drop:
            break
        keep = [x for x in keep if x not in drop]
    MF.write(routed, cand, [x["lines"] for x in keep])
    return cand, keep, found, round(time.time() - t0)


def main(stem, chain, scope, outdir):
    from router.fr_keepout import last_pass
    d = json.load(open(AD / (stem + ".json")))
    opens = [o for o in d["list"] if scope == "all" or o["class"] == "via"]
    ev = ED / stem / "s0"
    routed, inp = ev / "routed.kicad_pcb", ev / "fr-work/input.kicad_pcb"
    before, _, bt0 = last_pass._score(routed, inp)
    outdir = Path(outdir)
    cur, rem, kept_total, secs, det = routed, list(opens), 0, 0, []
    for i, arm in enumerate(chain.split("+")):
        cur2, keep, found, s = stage(cur, inp, rem, arm, outdir / ("st%d%s" % (i, arm)), bt0, before)
        kd = [(x["o"]["net"], tuple(x["o"]["a"]), tuple(x["o"]["b"])) for x in keep]
        rem = [o for o in rem if (o["net"], tuple(o["a"]), tuple(o["b"])) not in kd]
        cur = cur2
        kept_total += len(keep)
        secs += s
        det.append("%s:found%d/kept%d/%ds" % (arm, found, len(keep), s))
    after, _, bt1 = last_pass._score(cur, inp)
    nt = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
    res = {"board": stem[9:30], "chain": chain, "scope": scope, "opens": len(opens), "kept": kept_total, "steps": det,
           "opens_before": before[1], "opens_after": after[1], "new_shorts": max(0, after[0] - before[0]),
           "new_drc": max(0, after[2] - before[2]), "new_types": nt, "s": secs, "final": str(cur)}
    (outdir / "res.json").write_text(json.dumps(res))
    print(json.dumps(res))


if __name__ == "__main__":
    main(*sys.argv[1:5])
