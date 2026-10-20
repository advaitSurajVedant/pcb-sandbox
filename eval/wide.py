"""The designers' wide widths in the rule sets (e10; the owner's answer (c) of 2026-10-20 15:02 in STATUS.md: "write the
designers' wide widths into the boards' rules"; task pcb-u6kj). Generator half: runs once per suite board, at suite-build
time, over the board's frozen e9 rule set (eval/rulesets.py, eval/rs_cases.py). eval.metrics reads nothing new: the
widths reach it through the rule set's .kicad_dru, as e9's class widths do.

RULES (every value in mm)
  pieces    the designer's routed board (eval.connectivity.raw_board), read by eval.widths.read_board: every segment and
            arc with a width; vias are no pieces. A suite net joins a designer net by pad keys (eval.widths.join, e8).
  necks     a piece lies in a neck the rule set already allows when its outline (the centre line between its end
            points, buffered by half its width) touches the courtyard of a part that has an "e9 neck" rule
            (input.rules.json parts[].neck, the part with a courtyard): there KiCad applies the neck, the later rule.
            The courtyard is the filled area of the part's F.CrtYd/B.CrtYd drawings on the suite's reference board
            (the designer's placement, same frame as the designer's board), from its closed outlines, else their
            convex hull. A net named by a neck rule of a part without courtyard (parts[].neck_nets) has its neck along
            its whole wire: it gets no wide width. When a footprint of the reference stands elsewhere on the
            designer's board (more than FRAME_TOL), no piece is in a neck (the narrowest piece anywhere counts).
  width     of a suite net: the narrowest designer piece of its joined net outside the necks, rounded down to 0.01
            (floor2). Written only when it is at least RATIO x the net's width in the e9 rule set (the effective class
            width of its input.kicad_pro, else the board's min track) and at least MIN_MM. So the designer's own
            copper meets it by construction. Clearance and via sizes stay the class's.
  skipped   a net with a quote in its name; a net whose neck runs along its whole wire; a net whose rule
            `A.NetName == '<name>'` would also catch another net name of the board under KiCad's compare (kicad_eq:
            * and ? in the literal are wildcards, case-insensitive), e.g. a designer's net "/Periphery/DSR*" beside
            "/Periphery/DSR". A skipped net gets no width in any of the three files; input.rules.json lists it.
  written   input.kicad_dru: the e9 text with, after its class width rules and before its part rules, one rule a width
            "e10 wide <w>" naming its nets (A.NetName); a later rule wins in KiCad 9.0.8, so a part's neck still
            applies inside its courtyard. input.kicad_pro: eval.widths.write_limits (e8's class form: a class
            "eval-width-<w>" that holds only track_width, priority below every other class, one escaped net-name
            pattern a net, put first; the board's min track unchanged), so the DSN a router exports from the project
            carries the width. input.rules.json: "wide" {rule, nets [...], skipped [...], frame}. A board without a
            wide net keeps its three files byte for byte.
  suite     eval/suites/rs/<suite>-rs2/: the e9 rs suite's six files a board (rs_cases.OVERLAY), the three above
            rewritten where a board has a wide net; the manifest is the e9 one with suite, evaluator, the hashes,
            "base" (the e9 rs manifest by path and sha256), "wide_generator", and "budget" when given (dev-v2: 600 s
            a board, the owner's answer (a) of 2026-10-20 15:02; eval.run_suite reads an rs manifest's own budget
            before the old manifest's).

    uv run python -m eval.wide build <dev-v2|place-v2> <out_dir>             the files under out_dir, one JSON line
    uv run python -m eval.wide freeze <dev-v2|place-v2> [--budget-s S]      the rs2 suite, one JSON line
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from eval import geom, rulesets, sexpr, widths

ROOT = Path(__file__).resolve().parent.parent
RATIO, MIN_MM, FRAME_TOL = 1.5, 0.3, 0.01
RULE = ("narrowest designer piece of the joined net outside the rule set's necks, floor 0.01 mm; written when "
        ">= 1.5 x the e9 width and >= 0.3 mm")
CRT_LAYERS = ("F.CrtYd", "B.CrtYd")
SUFFIX = "-rs2"
REWRITTEN = (rulesets.PRO, rulesets.DRU, rulesets.REC)


def floor2(v: float) -> float:
    return math.floor(v * 100 + 1e-6) / 100


def kicad_eq(literal: str, name: str) -> bool:
    """KiCad 9.0.8's `A.NetName == '<literal>'` in a DRC rule (libeval VALUE::EqualTo): a literal holding * or ? is a
    wildcard pattern (WildCompareString, * any run, ? one character, no escape), compared case-insensitively; any other
    literal is a case-insensitive equality. Only the literal is a pattern, never the net's own name."""
    rx = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in literal)
    return re.fullmatch(rx, name, re.IGNORECASE | re.DOTALL) is not None


def spill(net: str, names) -> list[str]:
    """The other net names of the board that the rule `A.NetName == '<net>'` would also catch, sorted."""
    return sorted(n for n in names if n != net and kicad_eq(net, n))


def _fp_spots(tree) -> dict:
    out = {}
    for fp in tree[1:]:
        if isinstance(fp, list) and sexpr.head(fp) in ("footprint", "module"):
            at = sexpr.find(fp, "at")
            out.setdefault(geom.ref_of(fp), []).append((float(at[1]), float(at[2])))
    return out


def frame_offset(ref_tree, raw_tree) -> float:
    """The largest distance between a footprint's spot on the reference and on the designer's board (refs once on
    both)."""
    a, b = _fp_spots(ref_tree), _fp_spots(raw_tree)
    common = [r for r in a if r in b and len(a[r]) == 1 and len(b[r]) == 1 and r not in ("", "?", "REF**")]
    return max((math.dist(a[r][0], b[r][0]) for r in common), default=0.0)


def _crt_shapes(fp):
    at = sexpr.find(fp, "at")
    fx, fy = float(at[1]), float(at[2])
    fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0

    def T(n):
        return geom.transform(fx, fy, fa, float(n[1]), float(n[2]))

    lines, pts = [], []
    for g in fp:
        if not isinstance(g, list) or str((sexpr.find(g, "layer") or [None, ""])[1]) not in CRT_LAYERS:
            continue
        h = sexpr.head(g)
        if h == "fp_line":
            seg = [T(sexpr.find(g, "start")), T(sexpr.find(g, "end"))]
        elif h == "fp_rect":
            (x0, y0), (x1, y1) = [(float(sexpr.find(g, k)[1]), float(sexpr.find(g, k)[2])) for k in ("start", "end")]
            seg = [geom.transform(fx, fy, fa, x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]
        elif h == "fp_poly":
            xs = [T(p) for p in sexpr.children(sexpr.find(g, "pts") or [], "xy")]
            seg = xs + xs[:1]
        elif h == "fp_circle":
            (cx, cy), (ex, ey) = [(float(sexpr.find(g, k)[1]), float(sexpr.find(g, k)[2])) for k in ("center", "end")]
            r = math.hypot(ex - cx, ey - cy)
            seg = [geom.transform(fx, fy, fa, cx + r * math.cos(2 * math.pi * i / 32), cy + r * math.sin(2 * math.pi * i / 32))
                   for i in range(33)]
        elif h == "fp_arc":
            seg = [T(sexpr.find(g, k)) for k in ("start", "mid", "end") if sexpr.find(g, k) is not None]
        else:
            continue
        if len(seg) >= 2:
            lines.append(seg)
            pts += seg
    return lines, pts


def courtyards(tree, refs) -> dict:
    """{ref: shapely geometry of its courtyard's filled area} for the refs given (each once on the board)."""
    from shapely.geometry import LineString, MultiPoint
    from shapely.ops import polygonize, unary_union

    out = {}
    for fp in tree[1:]:
        if not isinstance(fp, list) or sexpr.head(fp) not in ("footprint", "module"):
            continue
        ref = geom.ref_of(fp)
        if ref not in refs:
            continue
        lines, pts = _crt_shapes(fp)
        if not pts:
            continue
        polys = list(polygonize(unary_union([LineString(s) for s in lines])))
        out[ref] = unary_union(polys) if polys else MultiPoint(pts).convex_hull
    return out


def measure(case_dir, reference_pcb, raw_pcb) -> dict:
    """The wide nets of one board by the RULES: {"nets": [...], "skipped": [...], "frame": {...}}."""
    from shapely.geometry import LineString, Point

    case = Path(case_dir)
    pro = json.loads((case / rulesets.PRO).read_text())
    rec = json.loads((case / rulesets.REC).read_text())
    W0 = rec["board_rules"]["min_track_width"]["value"]
    tree = sexpr.parse_file(case / "input.kicad_pcb")
    ours = widths.board_of(tree)
    names = set(widths.netmap(tree).values()) | {n for n in ours.key_net.values() if n}
    ref_tree = sexpr.parse_file(reference_pcb)
    raw_tree = sexpr.parse_file(raw_pcb)
    des = widths.board_of(raw_tree)
    joined = widths.join(ours, des)
    off = frame_offset(ref_tree, raw_tree)
    necked = {p["ref"] for p in rec.get("parts", []) if p.get("neck") is not None and p.get("courtyard")}
    whole = {n for p in rec.get("parts", []) if p.get("neck") is not None for n in p.get("neck_nets", [])}
    crt = courtyards(ref_tree, necked) if off <= FRAME_TOL else {}
    by_net: dict[str, list] = {}
    for pc in des.pieces:
        if pc.net and pc.width > 0:
            by_net.setdefault(pc.net, []).append(pc)
    nets, skipped = [], []
    for net in sorted({n for n in ours.key_net.values() if n}):
        d = joined.get(net)
        if not d or not by_net.get(d):
            continue
        cls = rulesets._class_param(pro, net, "track_width") or W0
        pcs = by_net[d]
        free = []
        for pc in pcs:
            shape = (LineString(pc.ends) if len(set(pc.ends)) > 1 else Point(pc.ends[0])).buffer(pc.width / 2)
            if not any(shape.intersects(g) for g in crt.values()):
                free.append(pc.width)
        if not free:
            continue
        w = floor2(min(free))
        if w < RATIO * cls - 1e-9 or w < MIN_MM - 1e-9:
            continue
        row = {"net": net, "width": w, "class_width": round(cls, 4), "designer_net": d,
               "designer_min_all": round(min(p.width for p in pcs), 4), "pieces": len(pcs),
               "pieces_in_necks": len(pcs) - len(free)}
        if net in whole:
            skipped.append({**row, "why": "neck along the whole wire (part without courtyard)"})
        elif "'" in net or '"' in net:
            skipped.append({**row, "why": "quote in the net name"})
        elif hits := spill(net, names):
            skipped.append({**row, "why": "its rule would also catch another net (KiCad ==: * and ? wildcards, "
                                          "case-insensitive)", "also_matches": hits[:10]})
        else:
            nets.append(row)
    return {"rule": RULE, "nets": nets, "skipped": skipped,
            "frame": {"offset_mm": round(off, 4), "necked_parts": len(necked), "courtyards": len(crt)}}


def write(case_dir, out_dir, wide: dict) -> list[str]:
    """Write the board's three rewritten files under out_dir when it has a wide net, else byte copies. Returns the
    names rewritten."""
    case, out = Path(case_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    if not wide["nets"]:
        for n in REWRITTEN:
            shutil.copyfile(case / n, out / n)
        return []
    pro = json.loads((case / rulesets.PRO).read_text())
    new_pro = copy.deepcopy(pro)
    widths.write_limits(new_pro, {"nets": {r["net"]: [r["width"]] for r in wide["nets"]}, "board": None})
    lines = (case / rulesets.DRU).read_text().splitlines()
    at = next((i for i, s in enumerate(lines) if s.startswith('(rule "e9 fine pitch') or s.startswith('(rule "e9 neck')),
              len(lines))
    groups: dict[float, list] = {}
    for r in wide["nets"]:
        groups.setdefault(r["width"], []).append(r["net"])
    add = ["# e10 wide widths (eval/wide.py): the designer's narrowest width outside the necks, before the part rules"]
    for w, nets in sorted(groups.items()):
        cond = " || ".join(f"A.NetName == '{n}'" for n in sorted(nets))
        add.append(f"(rule \"e10 wide {rulesets.mm(w)}\" (condition \"{cond}\") (constraint track_width (min {rulesets.mm(w)})))")
    (out / rulesets.DRU).write_text("\n".join(lines[:at] + add + lines[at:]) + "\n")
    (out / rulesets.PRO).write_text(json.dumps(new_pro, indent=2) + "\n")
    rec = json.loads((case / rulesets.REC).read_text())
    rec["wide"] = wide
    (out / rulesets.REC).write_text(json.dumps(rec, indent=1) + "\n")
    return list(REWRITTEN)


def _cases(suite: str, dest: Path) -> list[tuple[str, Path, Path]]:
    """(id, e9 case folder with its rs files, reference board) of every board of the e9 rs suite, built under dest."""
    from eval import rs_cases

    name = rs_cases.resolve(f"{suite}-rs")
    if suite == "dev-v2":
        return [(c["id"], Path(c["input"]).parent, Path(c["input"]).parent / "reference.kicad_pcb")
                for c in rs_cases.cases(name, dest)]
    man = json.loads((ROOT / "eval/suites/place-v2.json").read_text())
    _m, root = rs_cases.place_view(name, ROOT / man.get("boards_root", "data/boards/placement"), dest)
    return [(b["id"], root / b["id"], root / b["id"] / "reference.kicad_pcb") for b in _m["boards"]]


def build(suite: str, out_dir, jobs: int = 6) -> list[dict]:
    from eval import connectivity

    out = Path(out_dir)
    cases = _cases(suite, out / "_e9")

    def one(c):
        bid, case, ref = c
        wide = measure(case, ref, connectivity.raw_board(bid))
        names = write(case, out / bid, wide)
        return {"id": bid, "rewritten": names, "nets": len(wide["nets"]), "skipped": len(wide["skipped"]),
                "frame": wide["frame"]}

    with ThreadPoolExecutor(jobs) as ex:
        return list(ex.map(one, cases))


def freeze(suite: str, jobs: int = 6, budget_s: float | None = None, replace: bool = False) -> dict:
    from eval import rs_cases
    from eval.suites import build as sb

    base_p = Path(rs_cases.resolve(f"{suite}-rs"))
    base = json.loads(base_p.read_text())
    name = f"{suite}{SUFFIX}"
    d = rs_cases.RS / name
    man_p = d / f"{name}.json"
    if man_p.exists() and not replace:
        raise SystemExit(f"{man_p} exists: an rs suite is frozen (--replace only before its release)")
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    tmp = sb.OUT / f"{name}-build"
    if tmp.exists():
        shutil.rmtree(tmp)
    rows = {r["id"]: r for r in build(suite, tmp, jobs)}
    boards = []
    for b in base["boards"]:
        bd = d / b["id"]
        bd.mkdir()
        sha = dict(b["sha256"])
        for n in rs_cases.OVERLAY:
            src = tmp / b["id"] / n if n in REWRITTEN else base_p.parent / b["id"] / n
            shutil.copyfile(src, bd / n)
            sha[n] = sb.sha256(bd / n)
        boards.append({**b, "sha256": dict(sorted(sha.items())), "wide_nets": rows[b["id"]]["nets"]})
    man = {**{k: v for k, v in base.items() if k != "boards"}, "suite": name, "evaluator": "e10",
           "base": {"suite": base["suite"], "manifest": str(base_p.relative_to(ROOT)), "sha256": sb.sha256(base_p)},
           "wide_generator": {"path": "eval/wide.py", "sha256": sb.sha256(Path(__file__)), "rule": RULE},
           "rule": base["rule"] + "; e10: input.kicad_pro, input.kicad_dru and input.rules.json carry the designers' "
                   "wide widths (eval/wide.py) on boards that have a wide net, the other files are the e9 rs suite's",
           "wide": {"boards": sum(1 for x in boards if x["wide_nets"]), "nets": sum(x["wide_nets"] for x in boards)}}
    if budget_s is not None:
        old = json.loads((ROOT / base["successor_of"]["manifest"]).read_text())
        man["budget"] = {**old["budget"], "wall_s_per_board": budget_s,
                         "note_e10": "the owner's answer (a) of 2026-10-20 15:02: 600 s a board on the routing suite"}
    man["boards"] = boards
    man_p.write_text(json.dumps(man, indent=1) + "\n")
    shutil.rmtree(tmp)
    return {"suite": name, "boards": len(boards), **man["wide"], "budget": (man.get("budget") or {}).get("wall_s_per_board"),
            "skipped": sum(r["skipped"] for r in rows.values()),
            "frame_offsets": {k: r["frame"]["offset_mm"] for k, r in rows.items() if r["frame"]["offset_mm"] > FRAME_TOL}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "freeze"])
    ap.add_argument("suite", choices=["dev-v2", "place-v2"])
    ap.add_argument("out_dir", nargs="?")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--budget-s", type=float)
    ap.add_argument("--replace", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "freeze":
        print(json.dumps(freeze(a.suite, a.jobs, a.budget_s, a.replace)))
        return 0
    if not a.out_dir:
        ap.error("build needs an out_dir")
    rows = build(a.suite, a.out_dir, a.jobs)
    (Path(a.out_dir) / "build.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(json.dumps({"suite": a.suite, "boards": len(rows), "with_wide": sum(1 for r in rows if r["nets"]),
                      "nets": sum(r["nets"] for r in rows), "skipped": sum(r["skipped"] for r in rows),
                      "frame_offsets": sum(1 for r in rows if r["frame"]["offset_mm"] > FRAME_TOL)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
