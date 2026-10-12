"""pcb-2cs8 [measure] (informational), a copy of fb_deleted_board.py: the grid is scripts/gridroute_hp.py with the
parts of env GRIDX (comma list of ARC, HOLE, MASK; empty = stock). Rows: runs/builder/grid-x/rows/<suite>__<board>__<tag>.json.
usage: grid_x_board.py <suite> <board> <dir> <reps> <tag>   (GRIDX in the environment)
Original text: pcb-koml [measure] (informational): one board. Rebuild the fallback input from a stored run (fb_reach_board.rebuild,
router's own functions, no Freerouting), check the witness (DRC counts == record fallback.before), then N replays of the
stock fallback() with the deadline the stored run left it. A wrapper (no edit under router/) records the board and DRC
report that drop_named_own reads in each round; the dropped groups are classed from them.
Classes: R required > used, G required <= used and actual < required, S other item is copper added in this replay,
X other type, U unclassed. Output: runs/builder/fb-deleted/rows/<suite>__<board>.json (+ table lines).
usage: fb_deleted_board.py <suite> <board> <dir> [reps=2]   (dir = stored run dir holding fr-work)"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "runs/builder/grid-v23b"
CPUS = set(range(8, 16)) | set(range(24, 32))
_ACT = re.compile(r"\(([^()]*?)\s([\d.]+)\s*mm;\s*actual\s+([\d.]+)\s*mm\)")
_NET = re.compile(r"\[([^\]]*)\]")


def find_pad(tree, uuid):
    stack = [tree]
    while stack:
        n = stack.pop()
        if isinstance(n, list):
            if n and n[0] == "pad":
                for c in n:
                    if isinstance(c, list) and c and c[0] == "uuid" and len(c) > 1 and str(c[1]) == uuid:
                        return n
            stack.extend(x for x in n if isinstance(x, list))
    return None


def vio_info(v, mine, own, tree, nets_of):
    """-> dict for one violation touching group `mine` (a set of uuids)."""
    its = v.get("items") or []
    other = [i for i in its if i.get("uuid") not in mine]
    o = other[0] if other else (its[0] if its else {})
    desc = o.get("description") or ""
    m = _ACT.search(v.get("description") or "")
    req, act = (float(m.group(2)), float(m.group(3))) if m else (None, None)
    kind = desc.split(" ")[0] if desc else "?"
    ou = o.get("uuid")
    mn = _NET.search(desc)
    shape = None
    if kind in ("Pad", "PTH", "SMD", "NPTH", "Through-hole") or "pad" in desc.lower():
        p = find_pad(tree, ou) if ou else None
        if p is not None and len(p) > 3:
            shape = str(p[3])
    return {"type": v.get("type"), "other": desc[:80], "other_kind": kind, "other_net": mn.group(1) if mn else "",
            "other_added": ou in own, "other_shape": shape, "required": req, "actual": act}


def klass(vi, used):
    t = vi["type"]
    if t in ("clearance", "hole_clearance", "copper_edge_clearance"):
        if vi["other_added"]:
            return "S"
        if t == "copper_edge_clearance":
            return "X"
        if vi["required"] is None:
            return "U"
        if vi["required"] > used + 1e-6:
            return "R"
        if vi["actual"] is not None and vi["actual"] < vi["required"] - 1e-6:
            return "G"
        return "U"
    if vi["other_added"]:
        return "S"
    return "X"


def main():
    suite, board, d = sys.argv[1], sys.argv[2], sys.argv[3]
    reps = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    os.environ["GRIDX"] = sys.argv[6] if len(sys.argv) > 6 else os.environ.get("GRIDX", "")
    os.sched_setaffinity(0, CPUS)
    os.environ.pop("FR_KEEPOUT_KEEP", None)
    import fb_reach_board as fbr
    from eval import geom, kicad_py, metrics, sexpr
    from router.fr_keepout import fallback, keepout
    src = ROOT / d
    log = src / ("candidate.log" if (src / "candidate.log").exists() else "router.log" if (src / "router.log").exists() else "stdout.txt")
    tag = sys.argv[5] if len(sys.argv) > 5 else (os.environ.get("GRIDX") or "stock").replace(",", "+")
    rec = [json.loads(x) for x in log.read_text(errors="replace").splitlines() if x.startswith("{")][-1]
    fb = rec["fallback"]
    scratch = OUT / "work" / f"{suite}__{board}__{tag}"
    scratch.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    row = {"suite": suite, "board": board, "dir": d, "gridx": os.environ.get("GRIDX", ""), "tag": tag, "record_before": fb["before"], "record_after": fb.get("after"),
           "record_batch_last": (fb.get("batches") or [{}])[-1].get("score")}
    built = fbr.rebuild(src, rec, scratch)
    w = fbr.witness(built["out"], built["input"])
    row["rebuilt"] = w
    row["witness"] = "pass" if w == fb["before"] else "fail"
    if row["witness"] != "pass":
        (OUT / "rows").mkdir(exist_ok=True)
        (OUT / "rows" / f"{suite}__{board}__{tag}.json").write_text(json.dumps(row))
        print(json.dumps(row))
        return
    left = fb["end_left_s"] + fb.get("drc0_s", 0) + sum(b.get("s", 0) for b in fb.get("batches", [])) \
        + (fb.get("cleanup") or {}).get("s", 0)
    row["deadline_s"] = round(left, 1)
    minima = keepout.board_minima(built["input"].with_suffix(".kicad_pro"))
    p = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/fb_used_clr.py"), str(built["input"]),
                        str(minima["min_clearance"])], capture_output=True, text=True)
    used = json.loads(p.stdout.strip().splitlines()[-1])
    row["used"] = used
    fallback.GRIDROUTE = ROOT / "scripts/gridroute_hp.py"
    orig = fallback.drop_named_own
    lines = []
    row["replays"] = []
    for k in range(reps):
        rd = scratch / f"rep{k}"
        if rd.exists():
            shutil.rmtree(rd)
        rd.mkdir(parents=True)
        out = rd / "out.kicad_pcb"
        shutil.copyfile(built["out"], out)
        pro = built["out"].with_suffix(".kicad_pro")
        if pro.exists():
            shutil.copyfile(pro, out.with_suffix(".kicad_pro"))
        before_fps = fallback.copper_fps(out)
        rounds = []

        def wrapped(board_p, before, run_drc, deadline, **kw):
            def rec_drc(path):
                n = len(rounds)
                cp = rd / f"round{n + 1}.kicad_pcb"
                shutil.copyfile(path, cp)
                res = run_drc(path)
                rounds.append({"board": cp, "report": res.get("report", res)})
                return res
            return orig(board_p, before, rec_drc, deadline, **kw)

        fallback.drop_named_own = wrapped
        t = time.monotonic()
        try:
            info = fallback.fallback(out, built["input"], time.monotonic() + left)
        finally:
            fallback.drop_named_own = orig
        s = round(time.monotonic() - t, 1)
        cl = info.get("cleanup") or {}
        bl = (info.get("batches") or [{}])[-1].get("score")
        rr = {"k": k, "s": s, "added": info.get("added"), "tried": info.get("tried"), "before": info.get("before"),
              "last_batch": bl, "after": info.get("after"), "cleanup": {x: cl.get(x) for x in
              ("rounds", "deleted", "own", "groups", "emptied", "by_deadline", "checked")},
              "end_left_s": info.get("end_left_s"), "rounds_seen": len(rounds)}
        rr["deleted_conn"] = (info["after"][1] - bl[1]) if bl and info.get("after") else None
        groups_out = []
        if rounds:
            tree = sexpr.parse_file(rounds[0]["board"])
            own = {geom.uuid_of(c) for c in geom.copper(tree) if fallback._fp(c) not in before_fps}
            nets = metrics.item_nets(tree)
            grp = fallback.own_groups(tree, own, nets)
            remaining = set(own)
            for ri, r in enumerate(rounds):
                rep = r["report"]
                named = metrics._bad_uuids(rep) & remaining
                if not named:
                    break
                gids = {grp[n] for n in named}
                gone = {u for u in remaining if grp.get(u) in gids}
                remaining -= gone
                for gid in gids:
                    mine = {u for u in gone if grp.get(u) == gid}
                    vs = []
                    for typ, lst in rep.items():
                        if typ != "violations" or not isinstance(lst, list):
                            continue
                        for v in lst:
                            if isinstance(v, dict) and v.get("items") and v.get("severity") in ("error", "exclusion"):
                                us = {i.get("uuid") for i in v["items"]}
                                if us & mine:
                                    v2 = dict(v)
                                    v2.setdefault("type", v.get("type") or typ)
                                    vs.append(vio_info(v2, mine, own, tree, nets))
                    cls = [klass(x, used["used_mm"]) for x in vs]
                    c = Counter(cls).most_common()
                    if not c:
                        g = "U"
                    elif len(c) > 1 and c[0][1] == c[1][1]:
                        g = "U"
                    else:
                        g = c[0][0]
                    gnet = nets.get(next(iter(mine)), "")
                    groups_out.append({"round": ri + 1, "group": f"{ri + 1}.{len(groups_out)}", "net": gnet,
                                       "n_items": len(mine), "class": g, "viol": vs[:8], "n_viol": len(vs),
                                       "vclasses": dict(Counter(cls))})
        rr["groups"] = groups_out
        row["replays"].append(rr)
        shutil.rmtree(rd, ignore_errors=True)
    shutil.rmtree(scratch, ignore_errors=True)
    (OUT / "rows").mkdir(exist_ok=True)
    (OUT / "rows" / f"{suite}__{board}__{tag}.json").write_text(json.dumps(row))
    print(json.dumps({"suite": suite, "board": board, "witness": "pass", "used": used["used_mm"],
                      "reps": [{"s": r["s"], "del": r["deleted_conn"], "g": dict(Counter(g["class"] for g in r["groups"])),
                                "left": r["end_left_s"]} for r in row["replays"]]}))


if __name__ == "__main__":
    main()
