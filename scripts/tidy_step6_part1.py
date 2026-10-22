"""pcb-03uu part 1: straighten(medium) + pack upper bound on v37's 3 e10 runs. Informational."""
import json
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from eval import drc, layout, metrics, structure, tidy  # noqa: E402
from router.tidy import straighten  # noqa: E402
import tidy_pack_part1 as P  # noqa: E402

OUT = ROOT / "runs/builder/tidy-small-step6"


def work(t):
    bid, side, band, c = t
    d = ROOT / ("runs/eval/fr-keepout@v37-e10-" + side + "/" + P.SUITE + "/" + bid + "/s0")
    b = structure.read_board(str(d / "routed.kicad_pcb"))
    base = tidy.numbers(b, c)
    kept = None
    sb = b
    if band == "medium":
        o = OUT / side / bid
        o.mkdir(parents=True, exist_ok=True)
        rj = d / "input.rules.json"
        cc = layout.c_of(json.loads(rj.read_text())) if rj.is_file() else 0.2
        try:
            st = straighten.straighten(d / "routed.kicad_pcb", o / "straight.kicad_pcb", d / "input.kicad_pcb", cc)
            if st["edits"]:
                for f in ("routed.kicad_pro", "routed.kicad_dru"):
                    if (d / f).is_file():
                        (o / ("straight" + f[6:])).write_bytes((d / f).read_bytes())
                a = drc.run(d / "routed.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY)
                z = drc.run(o / "straight.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY)
                kept = z["errors"] <= a["errors"] and z["unconnected"] <= a["unconnected"] and z["shorts"] <= a["shorts"]
                if kept:
                    sb = structure.read_board(str(o / "straight.kicad_pcb"))
        except Exception as e:
            kept = "err " + repr(e)[:80]
    sonly = tidy.numbers(sb, c)
    moved, new = P.pack(sb, c)
    b2 = dict(sb)
    b2["wires"] = [tuple(w) for w in new]
    return bid, side, base, sonly, tidy.numbers(b2, c), moved, kept


def main():
    os.sched_setaffinity(0, {0, 1, 2, 3})
    tasks = []
    for r in P.NUM:
        if r["side"] in ("r1", "r2", "r3") and r["clean"] and r["band"] in ("small", "medium"):
            tasks.append((r["board"], r["side"], r["band"], float(P.RECS[r["board"]]["c_mm"])))
    with Pool(4) as pool:
        res = pool.map(work, tasks, chunksize=1)
    band = {r["board"]: r["band"] for r in P.NUM}
    des = {r["board"]: r for r in P.NUM if r["side"] == "designer"}
    sides = ("r1", "r2", "r3")
    bar = {s: {} for s in sides}
    cand = {s: {} for s in sides}
    so = {s: {} for s in sides}
    kept = defaultdict(list)
    for bid, s, base, sonly, new, moved, k in res:
        bar[s][bid] = {"clean": True, "nums": base}
        so[s][bid] = {"clean": True, "nums": sonly}
        cand[s][bid] = {"clean": True, "nums": new}
        if band[bid] == "medium":
            kept[bid].append(k)
    keep = set.intersection(*(set(bar[s]) for s in sides))

    def f(x):
        return {s: {b: v for b, v in x[s].items() if b in keep} for s in sides}

    bar, cand, so = f(bar), f(cand), f(so)
    lines = ["# pcb-03uu part 1: straighten(medium)+pack upper bound (builder numbers, informational)", ""]
    go = False
    for name, cs in (("straighten(medium)+pack", cand), ("medium straighten only (informational)", so)):
        out = tidy.decide([bar[s] for s in sides], [cs[s] for s in sides], des, band, [0, 0, 0], [0, 0, 0])
        lines.append("### " + name)
        anyworse = False
        for bd, v in out["bands"].items():
            lines.append("## %s (n=%d) closer=%s worse=%s" % (bd, v["n_domain"], v["closer"], v["worse"]))
            anyworse = anyworse or bool(v["worse"])
            for k, p in v["numbers"].items():
                lines.append("- %s: M=%s floor=%s %s (closer %d, worse %d, n %d)" % (
                    k, p["median_change"], p["floor"], p["state"], p["boards_closer"], p["boards_worse"], p["n"]))
            if name.startswith("straighten(medium)+pack") and len(v["closer"]) >= 2:
                go = True
        if name.startswith("straighten(medium)+pack"):
            go = go and not anyworse
    lines += ["", "straighten kept per medium board: " + json.dumps({b[8:30]: v for b, v in kept.items()}),
              "PRE-RULED go to part 2: %s" % go]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "part1.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main()
