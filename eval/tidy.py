"""Evaluator e12 (pcb-932l; the owner's answer (A) of 2026-10-22 06:34, comms/rfc/2026-10-21-small-board-tidiness.md):
the tidiness numbers of a routed board against the designer's board, shown on every row as detail.tidy (no tier, flag
or rule of tiers() reads it), and the tidy_gain rule over stored runs (decide below; eval/PROTOCOL.md section 17).

THE NUMBERS (units mm; the same definitions as the builder's informational m1-m7, router/tidy/metrics.py, written again
here without importing router/; moved unchanged from scoreboard/tools/tidy_numbers.py of pcb-932l step 1). A board is
read with eval.structure.read_board / read_tree: wires (x1, y1, x2, y2, width, layer, net), arcs as two chords; vias
(x, y, d, span, net); pads with net, cx, cy. Wires and vias without a net are left out.
  m1_vias            netted vias; m1_vias_per_net = vias / routed nets (nets with at least one wire)
  m2_detour          wire length / sum over routed nets of the Manhattan minimum spanning tree of the net's pad centres
                     (None when that sum is 0)
  m3_bends_per_10mm  wire ends (layer, net, point rounded to 1 um) shared by exactly 2 wires turning by >= 30 deg,
                     per 10 mm of wire
  m4_axis            sum over layers of max(length within 5 deg of horizontal, of vertical) / wire length
  m5_side_by_side    share of wire length that has a wire of another net beside it: same layer, directions within 5 deg,
                     overlapping along it, centre distance at the overlap's middle <= 3 x (mean width + c)
  m6_bundles         share of routed nets whose longest wire has >= 2 other nets beside it, each over >= 1 mm
  m7_one_layer       share of routed nets with no via
One difference from the builder's code, on purpose: the neighbour search reaches every wire within the side-by-side
distance (the builder's 2 mm grid margin can miss a neighbour of a wide wire whose limit is above 2 mm).
c = the board's clearance frozen in its e11 structure record (eval/structure_records/).

THE RECORDS (eval/tidy_records/<suite>.json, frozen once by `python -m eval.tidy freeze`): per board, keyed like the
structure records by the sha256 of the board's input.layout.json: band (the suite file's), c_mm (the structure
record's), the designer's seven numbers on the KiCad 9.0.8 resave whose sha256 is the structure record's
designer_source_sha256.

THE GAIN RULE (decide; pcb-932l, the lead's rulings of REVIEW c20261022-082316-c1): CHOSEN = m5, m3, m6 (two-sided:
distance |x - designer|); m1 and m4 are one-sided (being below the designer's vias, or more axis-aligned than the
designer, is never worse; shown only). FLOORS per chosen number and size band = the 90th percentile of per-board
run-to-run |change| over v37's 3 e10 runs, boards clean in all 3 runs in the band (runs/referee/pcb-932l/s2/
band_floors.json). Per band: D = boards clean in every run on both sides; per board change = distance(median of the
bar runs) - distance(median of the candidate runs) (positive = closer); M = median change over D; closer M > floor,
worse M < -floor. tidy_gain yes iff no board clean in every bar run is lost, no T0/T1 failure is added, mean T2 is down
by at most .005, AND some band is closer on >= 2 chosen numbers, AND no band is worse on any chosen number.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from eval import layout, structure  # noqa: E402

VERSION = 1
ANG = 5.0
BEND = 30.0
BAND = 3.0
OVERLAP_MM = 1.0
CELL = 2.0
EPS = 1e-6
KEYS = ("m1_vias_per_net", "m2_detour", "m3_bends_per_10mm", "m4_axis", "m5_side_by_side", "m6_bundles",
        "m7_one_layer")
HIGHER_BETTER = frozenset({"m4_axis", "m5_side_by_side", "m6_bundles", "m7_one_layer"})
# Side of each number's distance to the designer: "two" = |x - d|; "one" = max(0, x - d) (m1: more vias than the
# designer is worse, fewer never) or max(0, d - x) (m4: less axis-aligned is worse, more never).
SIDE = {"m1_vias_per_net": "one_above", "m2_detour": "two", "m3_bends_per_10mm": "two", "m4_axis": "one_below",
        "m5_side_by_side": "two", "m6_bundles": "two", "m7_one_layer": "two"}
CHOSEN = ("m5_side_by_side", "m3_bends_per_10mm", "m6_bundles")
BANDS = ("small", "medium", "large")
FLOORS = {"m5_side_by_side": {"small": 0.0, "medium": 0.0042, "large": 0.0},
          "m3_bends_per_10mm": {"small": 0.0012, "medium": 0.0683, "large": 0.0028},
          "m6_bundles": {"small": 0.0, "medium": 0.0286, "large": 0.0}}
T2_FLOOR = -0.005
NEED_CLOSER = 2
RECORDS = ROOT / "eval" / "tidy_records"
REC_KEYS = {"band", "c_mm", "designer"}


def seg_len(w) -> float:
    return math.hypot(w[2] - w[0], w[3] - w[1])


def direction(w) -> float:
    return math.degrees(math.atan2(w[3] - w[1], w[2] - w[0])) % 180.0


def turn(a: float, b: float) -> float:
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def mst_manhattan(pts: list[tuple[float, float]]) -> float:
    """Prim's tree length over Manhattan distance."""
    if len(pts) < 2:
        return 0.0
    rest = {i: abs(pts[i][0] - pts[0][0]) + abs(pts[i][1] - pts[0][1]) for i in range(1, len(pts))}
    total = 0.0
    while rest:
        j = min(rest, key=lambda k: rest[k])
        total += rest.pop(j)
        for i in rest:
            d = abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
            if d < rest[i]:
                rest[i] = d
    return total


def beside(wires: list[tuple], c: float) -> tuple[dict[int, float], dict[int, set]]:
    """{wire index: length of it with another net's wire beside it}, {wire index: other nets beside it over >= 1 mm}."""
    long = [i for i, w in enumerate(wires) if seg_len(w) > EPS]
    if not long:
        return {}, {}
    reach = BAND * (max(wires[i][4] for i in long) + c)  # the largest side-by-side limit on this board
    pad = math.ceil(reach / CELL)
    grid: dict[tuple, list[int]] = defaultdict(list)

    def cells(w, m: int):
        x0, x1 = sorted((w[0], w[2]))
        y0, y1 = sorted((w[1], w[3]))
        for gx in range(math.floor(x0 / CELL) - m, math.floor(x1 / CELL) + m + 1):
            for gy in range(math.floor(y0 / CELL) - m, math.floor(y1 / CELL) + m + 1):
                yield gx, gy

    for i in long:
        for g in cells(wires[i], 0):
            grid[(wires[i][5],) + g].append(i)
    cover, nets = {}, {}
    for i in long:
        a = wires[i]
        la = seg_len(a)
        ux, uy = (a[2] - a[0]) / la, (a[3] - a[1]) / la
        da = direction(a)
        near = set()
        for g in cells(a, pad):
            near.update(grid.get((a[5],) + g, ()))
        spans, per = [], defaultdict(float)
        for j in near:
            b = wires[j]
            if j == i or b[6] == a[6] or turn(da, direction(b)) > ANG:
                continue
            lim = BAND * ((a[4] + b[4]) / 2 + c)
            t1 = (b[0] - a[0]) * ux + (b[1] - a[1]) * uy
            n1 = -(b[0] - a[0]) * uy + (b[1] - a[1]) * ux
            t2 = (b[2] - a[0]) * ux + (b[3] - a[1]) * uy
            n2 = -(b[2] - a[0]) * uy + (b[3] - a[1]) * ux
            lo, hi = max(0.0, min(t1, t2)), min(la, max(t1, t2))
            if hi <= lo:
                continue
            mid = (lo + hi) / 2
            n = n1 if abs(t2 - t1) < 1e-9 else n1 + (n2 - n1) * (mid - t1) / (t2 - t1)
            if abs(n) <= lim:
                spans.append((lo, hi))
                per[b[6]] += hi - lo
        spans.sort()
        covered, end = 0.0, -math.inf
        for lo, hi in spans:
            lo = max(lo, end)
            if hi > lo:
                covered += hi - lo
                end = hi
        cover[i] = covered
        nets[i] = {n for n, v in per.items() if v >= OVERLAP_MM}
    return cover, nets


def numbers(board: dict, c: float) -> dict:
    """m1..m7 of a board read by eval.structure.read_board, with c = the board's clearance (mm)."""
    wires = [w for w in board["wires"] if w[6]]
    vias = [v for v in board["vias"] if v[4]]
    pads: dict[str, list] = defaultdict(list)
    for p in board["pad_list"]:
        if p.net:
            pads[p.net].append((p.cx, p.cy))
    routed = {w[6] for w in wires}
    total = sum(seg_len(w) for w in wires)
    tree = sum(mst_manhattan(pads[n]) for n in routed)
    out: dict = {"wires": len(wires), "wire_mm": round(total, 2), "nets": len(routed), "m1_vias": len(vias)}
    out["m1_vias_per_net"] = round(len(vias) / len(routed), 3) if routed else 0.0
    out["m2_detour"] = round(total / tree, 3) if tree > 0 else None
    ends: dict[tuple, list] = defaultdict(list)
    for w in wires:
        if seg_len(w) > EPS:
            for x, y in ((w[0], w[1]), (w[2], w[3])):
                ends[(w[5], w[6], round(x, 3), round(y, 3))].append(w)
    bends = sum(1 for ws in ends.values() if len(ws) == 2 and turn(direction(ws[0]), direction(ws[1])) >= BEND)
    out["m3_bends_per_10mm"] = round(bends * 10 / total, 3) if total > 0 else 0.0
    main = 0.0
    for lay in {w[5] for w in wires}:
        on = [w for w in wires if w[5] == lay]
        h = sum(seg_len(w) for w in on if turn(direction(w), 0.0) <= ANG)
        v = sum(seg_len(w) for w in on if turn(direction(w), 90.0) <= ANG)
        main += max(h, v)
    out["m4_axis"] = round(main / total, 3) if total else None
    cover, nets = beside(wires, c)
    out["m5_side_by_side"] = round(sum(cover.values()) / total, 3) if total else None
    longest: dict[str, int] = {}
    for i, w in enumerate(wires):
        if w[6] not in longest or seg_len(w) > seg_len(wires[longest[w[6]]]):
            longest[w[6]] = i
    out["m6_bundles"] = (round(sum(1 for i in longest.values() if len(nets.get(i, ())) >= 2) / len(routed), 3)
                         if routed else None)
    out["m7_one_layer"] = round(len(routed - {v[4] for v in vias}) / len(routed), 3) if routed else None
    return out


def dist(x: float, des: float, side: str) -> float:
    if side == "one_above":
        return max(0.0, x - des)
    if side == "one_below":
        return max(0.0, des - x)
    return abs(x - des)


# ---- records and the row block -------------------------------------------------------------------------------------

_INDEX: dict | None = None


def index(records_dir=None) -> dict:
    """{sha256 of a board's input.layout.json: record} over every <records_dir>/*.json (eval/tidy_records/ by default,
    read once); a key held by two records that differ beyond "board" maps to None (refused)."""
    global _INDEX
    if records_dir is None and _INDEX is not None:
        return _INDEX
    out: dict = {}
    for f in sorted(Path(records_dir or RECORDS).glob("*.json")):
        for _bid, e in sorted(json.loads(f.read_text())["boards"].items()):
            k, rec = e["layout_sha256"], e["record"]
            if k not in out:
                out[k] = rec
            elif out[k] is not None and {**out[k], "board": None} != {**rec, "board": None}:
                out[k] = None
    if records_dir is None:
        _INDEX = out
    return out


def record_of(input_board, records_dir=None) -> dict | None:
    """The frozen tidy record of the board tiers() scores (by the sha256 of its <stem>.layout.json); None when there is
    none. Raises ValueError on a refused key or a malformed record."""
    p = Path(input_board).with_suffix(layout.LAYOUT_SUFFIX)
    if not p.is_file():
        return None
    k = hashlib.sha256(p.read_bytes()).hexdigest()
    idx = index(records_dir)
    if k not in idx:
        return None
    rec = idx[k]
    if rec is None:
        raise ValueError(f"{p.name}: two different tidy records hold its key {k[:12]}")
    if not (isinstance(rec, dict) and REC_KEYS <= set(rec)):
        raise ValueError(f"{p.name}: not a tidy record (band, c_mm, designer)")
    return rec


def block(legal_tree, rec: dict) -> dict:
    """detail.tidy of a row: the seven numbers on the legal copper, the designer's, and each distance; never raises."""
    try:
        v = numbers(structure.read_tree(legal_tree), float(rec["c_mm"]))
        d = rec["designer"]
        gap = {k: (round(dist(v[k], d[k], SIDE[k]), 6) if isinstance(v.get(k), (int, float))
                   and isinstance(d.get(k), (int, float)) else None) for k in KEYS}
        return {"tool_version": VERSION, "counts": False, "band": rec["band"], "version": v,
                "designer": {k: d.get(k) for k in KEYS}, "distance": gap, "side": SIDE, "chosen": list(CHOSEN)}
    except Exception as e:  # noqa: BLE001 - recorded in the block, never raised into tiers()
        return {"tool_version": VERSION, "counts": False, "error": f"{type(e).__name__}: {e}"[:300]}


def row_block(input_board, legal_tree, records_dir=None) -> dict | None:
    """detail.tidy of a tiers() row (e12): None when the board has no tidy record; never raises."""
    try:
        rec = record_of(input_board, records_dir)
    except Exception as e:  # noqa: BLE001 - recorded in the block, never raised into tiers()
        return {"tool_version": VERSION, "counts": False, "error": f"{type(e).__name__}: {e}"[:300]}
    return None if rec is None else block(legal_tree, rec)


# ---- the gain rule ---------------------------------------------------------------------------------------------------

def new01(bar: list[dict], cand: dict) -> bool:
    t0 = any(b.get("t0") is True for b in bar) and cand.get("t0") is not True
    t1 = any(b.get("t1") == 0 for b in bar) and (cand.get("t1") is None or cand["t1"] > 0)
    return t0 or t1


def decide(bar: list[dict], cand: list[dict], des: dict, band: dict, mean_bar: list[float], mean_cand: list[float],
           chosen=None, floors=None) -> dict:
    """bar/cand: one dict per run, board -> {"clean": bool, "t0": .., "t1": .., "nums": {k: value}}; des: board ->
    {k: value}; band: board -> small|medium|large; mean_*: each run's mean T2 (None as 0, all boards)."""
    chosen = CHOSEN if chosen is None else tuple(chosen)
    floors = FLOORS if floors is None else floors
    boards = sorted(set.intersection(*(set(r) for r in bar + cand)))
    A = {b for b in boards if all(r[b]["clean"] for r in bar)}
    C = {b for b in boards if all(r[b]["clean"] for r in cand)}
    lost = sorted(A - C)
    added = sorted(b for b in boards if any(new01([r[b] for r in bar], c[b]) for c in cand))
    dT2 = sum(mean_cand) / len(mean_cand) - sum(mean_bar) / len(mean_bar)
    D = sorted(A & C)
    bands: dict = {}
    for bd in BANDS:
        Db = [b for b in D if band.get(b) == bd]
        per: dict = {}
        for k in chosen:
            side, floor = SIDE[k], floors[k].get(bd)
            ch = {}
            for b in Db:
                bv = [r[b]["nums"].get(k) for r in bar]
                cv = [r[b]["nums"].get(k) for r in cand]
                d = des.get(b, {}).get(k)
                if d is None or any(v is None for v in bv + cv):
                    continue
                ch[b] = dist(statistics.median(bv), d, side) - dist(statistics.median(cv), d, side)
            m = statistics.median(ch.values()) if ch else None
            if m is None or floor is None:
                state = "even"
            else:
                state = "closer" if m > floor + 1e-9 else "worse" if m < -floor - 1e-9 else "even"
            f = 0.0 if floor is None else floor
            per[k] = {"side": side, "floor": floor, "n": len(ch), "median_change": None if m is None else round(m, 6),
                      "state": state, "boards_closer": sum(v > f + 1e-9 for v in ch.values()),
                      "boards_worse": sum(v < -f - 1e-9 for v in ch.values()),
                      "per_board": {b: round(v, 6) for b, v in ch.items()}}
        bands[bd] = {"n_domain": len(Db), "numbers": per,
                     "closer": [k for k in per if per[k]["state"] == "closer"],
                     "worse": [k for k in per if per[k]["state"] == "worse"]}
    win = [bd for bd in BANDS if len(bands[bd]["closer"]) >= NEED_CLOSER]
    bad = [bd for bd in BANDS if bands[bd]["worse"]]
    conds = {"none_lost": not lost, "no_T0_T1_added": not added, "mean_T2": dT2 >= T2_FLOOR - 1e-9,
             "closer_on_2_in_a_band": bool(win), "worse_in_no_band": not bad}
    why = []
    if lost:
        why.append(f"lost {len(lost)} of the {len(A)} boards clean in every bar run")
    if added:
        why.append(f"T0/T1 failures added on {len(added)} boards")
    if not conds["mean_T2"]:
        why.append(f"mean T2 change {dT2:+.6f} below {T2_FLOOR}")
    if not win:
        why.append(f"no band closer on {NEED_CLOSER} chosen numbers")
    for bd in bad:
        why.append(f"{bd} boards worse on {', '.join(bands[bd]['worse'])}")
    ok = all(conds.values())
    rule = ("tidy gain (owner's answer (A), 2026-10-22; per size band): "
            + ("; ".join(f"{bd} boards closer to the designers on {', '.join(bands[bd]['closer'])}" for bd in win)
               + ", worse in no band, no board lost, no T0/T1 added, mean T2 within 0.005" if ok else "; ".join(why))
            + f"; {len(D)} boards clean in every run on both sides "
            + "/".join(str(bands[bd]["n_domain"]) for bd in BANDS) + f"; mean T2 {dT2:+.6f}")
    return {"verdict": "yes" if ok else "no", "rule": rule, "conditions": conds, "bands": bands,
            "closer_bands": win, "worse_bands": bad, "lost": lost, "T0_T1_added": added,
            "mean_T2_change": round(dT2, 6), "n_domain": len(D), "n_bar_clean_every": len(A),
            "n_cand_clean_every": len(C)}


# ---- freezing --------------------------------------------------------------------------------------------------------

def freeze(suite: str, designers_dir, out_dir=None) -> dict:
    """Write <out_dir>/<suite>.json (eval/tidy_records/ by default) once: per board of the suite's e11 structure record
    file, the designer's numbers on the resave whose sha256 is the record's designer_source_sha256, the record's c_mm
    and layout key, and the suite file's band."""
    out = Path(out_dir or RECORDS) / f"{suite}.json"
    if out.exists():
        raise FileExistsError(f"{out} exists: records are frozen once")
    src = structure.RECORDS / f"{suite}.json"
    sdoc = json.loads(src.read_text())
    man_p = ROOT / sdoc["manifest"]
    band = {b["id"]: b["band"] for b in json.loads(man_p.read_text())["boards"]}
    boards = {}
    for b, e in sorted(sdoc["boards"].items()):
        rec = e["record"]
        p = Path(designers_dir) / f"{b}.kicad_pcb"
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if sha != rec["designer_source_sha256"]:
            raise ValueError(f"{b}: the designer's resave is not the structure record's ({sha[:12]})")
        nums = numbers(structure.read_board(p), float(rec["c_mm"]))
        boards[b] = {"layout_sha256": e["layout_sha256"],
                     "record": {"board": b, "version": VERSION, "band": band[b], "c_mm": rec["c_mm"],
                                "designer": nums, "designer_source_sha256": sha}}
    doc = {"suite": suite, "tool_version": VERSION, "structure_records": src.relative_to(ROOT).as_posix(),
           "structure_records_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
           "manifest": sdoc["manifest"], "manifest_sha256": hashlib.sha256(man_p.read_bytes()).hexdigest(),
           "key": "sha256 of the board's input.layout.json", "boards": boards}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, sort_keys=True) + "\n")
    return doc


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="python -m eval.tidy")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("freeze", help="freeze a suite's tidy records into eval/tidy_records/")
    f.add_argument("suite")
    f.add_argument("--designers", required=True, help="folder of KiCad 9.0.8's resaves of the designers' boards")
    a = ap.parse_args(argv)
    d = freeze(a.suite, a.designers)
    print(json.dumps({"suite": a.suite, "boards": len(d["boards"])}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
