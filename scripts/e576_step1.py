"""E576 step 1 (offline, informational): lone needless vias (ours > 0, designer 0, not in a bundle, not power) and a
one-layer re-lay replay with the own finisher's maze (hole clearance on), DRC-gated per batch.
Usage: uv run python scripts/e576_step1.py [board-id-substring ...]   -> runs/e576/step1.json (+ per-board json)"""
from __future__ import annotations

import glob
import json
import math
import os
import re
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ["PCB_E571_HOLE_CLR"] = "1"

import router.learn.viaspot.maze_finisher as MF  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402
import importlib.util  # noqa: E402

sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sp.loader.exec_module(A)

OUT = ROOT / "runs/e576"
OUT.mkdir(parents=True, exist_ok=True)
BLOCK = re.compile(r"\n\t\((segment|via|arc)\n(?:\t\t[^\n]*\n)*?\t\)(?=\n)")
NET = re.compile(r"\n\t\t\(net (\d+)\)")


def boards():
    res = []
    for f in sorted(glob.glob(str(ROOT / "runs/autopsy/fr-keepout@v74-e14-*/dev-v2-rs2/pcbench__*.json"))):
        d = json.load(open(f))
        res.append((d["board"], ROOT / d["routed"], ROOT / d["input"], Path(d["designer"]), d["run"][-2:]))
    for d in sorted(glob.glob(str(ROOT / "runs/e573/out/pcbench__*"))):
        bid = Path(d).name
        des = ROOT / "runs/fixtures" / bid[len("pcbench__"):] / "raw.kicad_pcb"
        res.append((bid, Path(d) / "routed.kicad_pcb", Path(d) / "input.kicad_pcb", des, "e573"))
    return res


def split_blocks(txt, ids):
    """-> (text without blocks of nets in ids, {net id: [(block, uuid)]})"""
    removed = {}

    def sub(m):
        nm = NET.search(m.group(0))
        if nm and int(nm.group(1)) in ids:
            u = re.search(r'\(uuid "([^"]+)"', m.group(0))
            removed.setdefault(int(nm.group(1)), []).append(u.group(1) if u else "")
            return ""
        return m.group(0)
    return BLOCK.sub(sub, txt), removed


def mst(pts):
    n = len(pts)
    if n < 2:
        return []
    inn, edges = {0}, []
    while len(inn) < n:
        best = min(((math.dist(pts[i], pts[j]), i, j) for i in inn for j in range(n) if j not in inn))
        edges.append((best[1], best[2]))
        inn.add(best[2])
    return edges


def lone_nets(rb, ri, des, found):
    bnets = {n for f in found for n in f["nets"]}
    ours, theirs, mm = {}, {}, {}
    for v in rb["vias"]:
        ours[rb["nets"][v[4]]] = ours.get(rb["nets"][v[4]], 0) + 1
    for v in des["vias"]:
        theirs[des["nets"][v[4]]] = theirs.get(des["nets"][v[4]], 0) + 1
    for t in rb["tracks"]:
        mm.setdefault(rb["nets"][t[6]], []).append(math.dist((t[0], t[1]), (t[2], t[3])))
    out = []
    for n, c in ours.items():
        if not n or theirs.get(n, 0) or n in bnets or A._is_power(n):
            continue
        out.append((n, c, sum(mm.get(n, [0]))))
    return out


def run_board(bid, routed, inp, designer, tag):
    t0 = time.time()
    rb = A.parse_board(str(routed))
    des = A.parse_board(str(designer)) if designer.exists() else None
    row = {"board": bid, "run": tag, "vias_ours": len(rb["vias"])}
    if des is None:
        row["error"] = "no designer board"
        return row
    bi = A.parse_board(Path(inp))
    found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
    lone = lone_nets(rb, bi, des, found)
    row.update(lone_nets=len(lone), lone_vias=sum(c for _, c, _ in lone),
               median_mm=round(statistics.median([m for _, _, m in lone]), 1) if lone else 0)
    if not lone:
        return row
    txt = routed.read_text()
    nid = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
    ids = {nid[n] for n, _, _ in lone if n in nid}
    before, _, bt0 = last_pass._score(routed, inp)
    row["before"] = list(before)
    stripped_txt, removed = split_blocks(txt, ids)
    work = OUT / bid
    work.mkdir(exist_ok=True)
    for ext in (".kicad_pro", ".kicad_dru"):
        for src in (routed, inp):
            if src.with_suffix(ext).exists():
                (work / ("base" + ext)).write_bytes(src.with_suffix(ext).read_bytes())
                break
    base = work / "base.kicad_pcb"
    base.write_text(stripped_txt)
    F = MF.Finisher(base, inp)
    blocked = {}
    laid = {}
    for n, c, _ in sorted(lone, key=lambda x: x[2]):
        k = F.idx.get(n)
        pads = F.pads_of.get(k, [])
        if len(pads) < 2:
            blocked[n] = "no pads"
            continue
        mask = ~0
        for p in pads:
            mask &= p[6]
        if not mask:
            blocked[n] = "pad on other layer"
            continue
        w = round(statistics.median([t[4] for t in rb["tracks"] if rb["nets"][t[6]] == n] or [0.25]), 3)
        res_all, ok = [], True
        for i, j in mst([(p[0], p[1]) for p in pads]):
            o = {"net": n, "a": (pads[i][0], pads[i][1]), "b": (pads[j][0], pads[j][1]), "width": w}
            try:
                r = F.lay(o, None, via_cost=1e6)
            except Exception as e:  # noqa: BLE001
                r = None
            if not r or r["vias"]:
                ok = False
                break
            F.paint(k, r["w"], r["segs"], r["vias"])
            res_all.append(r)
        if not ok:
            blocked[n] = "no path"
            continue
        laid[n] = res_all
    row["laid_found"] = len(laid)
    row["blocked"] = {}
    for v in blocked.values():
        row["blocked"][v] = row["blocked"].get(v, 0) + 1
    # DRC gate: drop nets whose new or old items are implicated; rebuild each round
    keep = dict(laid)
    cand = work / "cand.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if (work / ("base" + ext)).exists():
            (work / ("cand" + ext)).write_bytes((work / ("base" + ext)).read_bytes())
    ids_str = {n: ids_ for n, ids_ in ((n, nid[n]) for n in keep)}
    new_lines = {}
    for n, rs in keep.items():
        ls, uu = [], []
        for r in rs:
            a, b = MF.lines_for(F, nid, n, r)
            ls += a
            uu += b
        new_lines[n] = (ls, uu)
    dropped_drc = []
    after = bt1 = None
    for _ in range(6):
        # board = original with only kept nets stripped
        keepids = {nid[n] for n in keep}
        t2, _ = split_blocks(txt, keepids)
        i = t2.rstrip().rfind(")")
        cand.write_text(t2[:i].rstrip("\n") + "\n" + "".join("".join(new_lines[n][0]) for n in keep) + ")\n")
        after, report, bt1 = last_pass._score(cand, inp)
        newt = [t for t, c in bt1.items() if c > bt0.get(t, 0)]
        bad = MF.bad_uuids(report)
        drop = [n for n in keep if any(u in bad for u in new_lines[n][1]) or any(u in bad for u in removed.get(nid[n], []))]
        if (after[0] <= before[0] and after[1] <= before[1] and after[2] <= before[2] and not newt) or not drop:
            break
        for n in drop:
            keep.pop(n)
        dropped_drc += drop
    removed_vias = sum(c for n, c, _ in lone if n in keep)
    row.update(kept=len(keep), dropped_drc=len(dropped_drc), vias_removed=removed_vias,
               pct_removed=round(100 * removed_vias / max(1, row["lone_vias"]), 1),
               after=list(after) if after else None,
               new_types=sorted(t for t, c in (bt1 or {}).items() if c > bt0.get(t, 0)),
               clean_gate=bool(after and after[0] <= before[0] and after[1] <= before[1] and after[2] <= before[2]),
               seconds=round(time.time() - t0))
    return row


def main():
    sel = sys.argv[1:]
    rows = []
    for bid, r, i, d, tag in boards():
        if sel and not any(s in bid for s in sel):
            continue
        try:
            row = run_board(bid, r, i, d, tag)
        except Exception as e:  # noqa: BLE001
            row = {"board": bid, "run": tag, "error": repr(e)[:200]}
        rows.append(row)
        (OUT / "rows").mkdir(exist_ok=True)
        (OUT / "rows" / (bid + ".json")).write_text(json.dumps(row, indent=1))
        print(json.dumps({k: row.get(k) for k in ("board", "lone_nets", "lone_vias", "laid_found", "kept", "vias_removed", "clean_gate", "error")}), flush=True)


if __name__ == "__main__":
    main()
