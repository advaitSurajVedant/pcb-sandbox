"""pcb-dffb [measure]: sort the pinned router's too-thin track pieces (informational; no routing, no version).
  thin_pieces_place_v2.py run      -> runs/builder/thin-pieces/{table.tsv,pieces.tsv,summary.json}
Sets: P = preview routes (given = limit_net), S = placement-v4 stored r1..r3 (given = router input class width).
Pure parts (tested): classify_net, board_min, stage_of, piece_len.
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.getcwd())

OUT = Path("runs/builder/thin-pieces")
PREV = Path("runs/builder/pv2-4c-preview")
LIMITS = Path("runs/referee/pcb-bwt0/limits.tsv")
STORE = {n: Path(f"runs/eval/placement-v4-place-v2-e7-r{n}/place-v2") for n in (1, 2, 3)}
FIX = Path("runs/fixtures")
TOL = 0.001
ONE_STAGE_SHARE = 0.9


# ---- pure parts ----
def piece_len(pts: list[tuple[float, float]]) -> float:
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def classify_net(widths: list[float], given: float, net_min: float, board_min: float, designer_widths: int) -> str | None:
    """None if no piece is thinner than `given` - TOL. NECK-* when the net carries 2+ widths and some piece is not
    thin (the thin piece is not the whole net); else WHOLE-* by the net's narrowest piece."""
    if not widths or min(widths) >= given - TOL:
        return None
    thin = [w for w in widths if w < given - TOL]
    multi = len({round(w, 4) for w in widths}) > 1
    if multi and len(thin) < len(widths):
        return "NECK-DESIGNER" if designer_widths >= 2 else "NECK-OURS"
    w = min(widths)
    if w < board_min - TOL:
        return "WHOLE-UNDER-BOARD"
    if w < net_min - TOL:
        return "WHOLE-UNDER-NET"
    return "WHOLE-LEGAL"


def board_min(net_mins: dict[str, float], nets_with_track) -> float | None:
    v = [net_mins[n] for n in nets_with_track if n in net_mins]
    return min(v) if v else None


def stage_of(fp, first_pass: set, reroute: set, net: str, fallback_nets: set) -> str:
    if fp in first_pass:
        return "first-pass"
    if fp in reroute:
        return "reroute"
    if net in fallback_nets:
        return "grid-fallback"
    return "other"


def words(counts: dict, stage_counts: dict) -> tuple[str, str]:
    ours = counts.get("NECK-OURS", 0) + counts.get("WHOLE-UNDER-BOARD", 0)
    if ours >= 1:
        t = "TARGET-EITHER"
    elif counts.get("WHOLE-UNDER-NET", 0) >= 1:
        t = "TARGET-1B-ONLY"
    else:
        t = "NO-TARGET"
    tot = sum(stage_counts.values())
    s = "n/a" if tot == 0 else ("ONE-STAGE" if max(stage_counts.values()) / tot >= ONE_STAGE_SHARE else "MIXED")
    return t, s


# ---- board side ----
def _s(x):
    return x if isinstance(x, str) else str(x)


def pieces(path: Path):
    """-> list of (net, width, length_mm, fingerprint) for segments and arcs of a board."""
    from eval import geom, sexpr
    from router.fr_keepout import fallback
    t = sexpr.parse_file(path)
    names = {}
    for n in t:
        if isinstance(n, list) and len(n) >= 3 and _s(n[0]) == "net":
            names[_s(n[1])] = _s(n[2])
    out = []
    for c in geom.copper(t):
        h = sexpr.head(c)
        if h not in ("segment", "arc"):
            continue
        w = sexpr.find(c, "width")
        nn = sexpr.find(c, "net")
        if w is None or nn is None:
            continue
        net = _s(nn[2]) if len(nn) > 2 else names.get(_s(nn[1]), _s(nn[1]))
        pts = geom.copper_points(c)
        out.append((net, float(w[1]), piece_len(pts), fallback._fp(c)))
    return out


def fps(path: Path) -> set:
    if not path.exists():
        return set()
    return {p[3] for p in pieces(path)}


def read_limits(board: str):
    out = {}
    with open(LIMITS, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["suite"] == "place-v2" and r["board"] == board:
                out[r["net"]] = {"limit": float(r["limit_net"]), "ref": r["reference_net"], "given": float(r["given"])}
    return out


def designer_counts(board: str, lim: dict) -> dict[str, int]:
    from eval import sexpr
    p = FIX / board / "raw.kicad_pcb"
    names, seen = {}, defaultdict(set)
    t = sexpr.parse_file(p)
    for n in t:
        if isinstance(n, list) and len(n) >= 3 and _s(n[0]) == "net":
            names[_s(n[1])] = _s(n[2])
    for c in t:
        if isinstance(c, list) and c and _s(c[0]) in ("segment", "arc"):
            w, nn = sexpr.find(c, "width"), sexpr.find(c, "net")
            if w is not None and nn is not None:
                net = _s(nn[2]) if len(nn) > 2 else names.get(_s(nn[1]), _s(nn[1]))
                seen[net].add(round(float(w[1]), 4))
    return {n: len(seen.get(v["ref"], ())) for n, v in lim.items()}


def log_info(d: Path) -> dict:
    try:
        for ln in (d / "router.log").read_text().splitlines():
            if ln.startswith("{"):
                return json.loads(ln)
    except Exception:  # noqa: BLE001
        pass
    return {}


def fallback_nets(info: dict) -> set:
    s = set()
    for b in (info.get("fallback") or {}).get("batches", []) or []:
        s |= set(b.get("nets", []))
    return s


def given_from_dsn(d: Path) -> dict[str, float]:
    import screen_width_riser as sw
    txt = (d / "fr-work" / "board.dsn").read_text()
    return {n: v["width"] / 1000 for v in sw.classes(txt).values() for n in v["nets"]}


def analyse(d: Path, board: str, setname: str, rows: list, pcs: list, given_src: str, ctl: dict):
    routed = d / "routed.kicad_pcb"
    lim = read_limits(board)
    pl = pieces(routed)
    per = defaultdict(list)
    for net, w, ln, fp in pl:
        per[net].append((w, ln, fp))
    net_mins = {n: v["limit"] for n, v in lim.items()}
    bmin = board_min(net_mins, per.keys())
    dsn_given = given_from_dsn(d)
    if given_src == "limit":
        given = {n: v["limit"] for n, v in lim.items()}
    else:
        given = {n: dsn_given.get(n, v["given"]) for n, v in lim.items()}
        ctl.setdefault("dsn_vs_table_given_diff", {})[f"{board}/{setname}"] = sum(
            1 for n, v in lim.items() if n in dsn_given and abs(dsn_given[n] - v["given"]) > TOL)
    dc = designer_counts(board, lim)
    fw = d / "fr-work"
    first = fps(fw / "input.kicad_pcb")
    rer = set()
    for p in sorted(fw.glob("p2-out-*.kicad_pcb")):
        rer |= fps(p)
    fb = fallback_nets(log_info(d))
    for net, ps in per.items():
        if net not in lim:
            continue
        cl = classify_net([p[0] for p in ps], given[net], lim[net]["limit"], bmin, dc[net])
        if cl is None:
            continue
        thin_pcs = [p for p in ps if p[0] < given[net] - TOL]
        rows.append({"set": setname, "board": board, "net": net, "class": cl, "given": given[net],
                     "net_min": lim[net]["limit"], "board_min": bmin, "widths": sorted({round(p[0], 4) for p in ps}),
                     "designer_widths": dc[net], "n_pieces": len(ps), "n_thin": len(thin_pcs),
                     "thin_len_mm": round(sum(p[1] for p in thin_pcs), 2)})
        for w, ln, fp in thin_pcs:
            pcs.append({"set": setname, "board": board, "net": net, "class": cl, "width": w, "len_mm": round(ln, 3),
                        "stage": stage_of(fp, first, rer, net, fb)})


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, pcs, ctl = [], [], {"missing": []}
    res = json.loads((PREV / "result.json").read_text())
    pboards = sorted(b for b, r in res["boards"].items() if "preview_T2" in r)
    for b in pboards:
        analyse(PREV / b, b, "P", rows, pcs, "limit", ctl)
    sboards = sorted(p.name for p in STORE[1].iterdir() if (p / "routed.kicad_pcb").exists())
    for n, root in STORE.items():
        for b in sboards:
            d = root / b
            if (d / "routed.kicad_pcb").exists() and (d / "fr-work" / "board.dsn").exists():
                analyse(d, b, f"S{n}", rows, pcs, "dsn", ctl)
            else:
                ctl["missing"].append(f"S{n}/{b}")
    cols = ["set", "board", "net", "class", "given", "net_min", "board_min", "widths", "designer_widths", "n_pieces",
            "n_thin", "thin_len_mm"]
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    with open(OUT / "pieces.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["set", "board", "net", "class", "width", "len_mm", "stage"])
        for r in pcs:
            w.writerow([r[c] for c in ("set", "board", "net", "class", "width", "len_mm", "stage")])
    summ = {"controls": ctl}
    for s in ["P", "S1", "S2", "S3"]:
        rs = [r for r in rows if r["set"] == s]
        cnt = Counter(r["class"] for r in rs)
        pc = [p for p in pcs if p["set"] == s and p["class"] in ("NECK-OURS", "WHOLE-UNDER-BOARD", "WHOLE-UNDER-NET")]
        st = Counter(p["stage"] for p in pc)
        tw, sw_ = words(cnt, st)
        allst = Counter(p["stage"] for p in pcs if p["set"] == s)
        summ[s] = {"thin_nets": len(rs), "boards_with_thin": len({r["board"] for r in rs}), "classes": dict(cnt),
                   "stages_target_pieces": dict(st), "stages_all_pieces": dict(allst),
                   "target_word": tw, "stage_word": sw_,
                   "thin_len_mm_by_class": {c: round(sum(r["thin_len_mm"] for r in rs if r["class"] == c), 1) for c in cnt}}
        # class sum control per board
        bad = [b for b in {r["board"] for r in rs} if sum(1 for r in rs if r["board"] == b) != sum(
            1 for r in rs if r["board"] == b and r["class"])]
        summ[s]["class_sum_mismatch_boards"] = bad
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({s: {k: summ[s][k] for k in ("thin_nets", "boards_with_thin", "classes", "target_word", "stage_word")}
                      for s in ("P", "S1", "S2", "S3")}))


if __name__ == "__main__":
    run() if len(sys.argv) > 1 and sys.argv[1] == "run" else print(__doc__)
