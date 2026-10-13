#!/usr/bin/env python3
"""Width limit of every net of every suite board, from the designer's board (pcb-bwt0). INFORMATIONAL: scores
nothing, reads no row and no tier, routes nothing, builds no suite file, changes no rule file. It tables, from the
INPUT side of the four suites, the designer's narrowest track width on each net (the limit) beside the class width
the suite's input project file gives that net, and counts how many boards' rule files would change if the limits
were written into them (option 4C of comms/rfc/2026-10-13-track-width-rule.md, with letter 1B or 1A).

RULES, fixed in this text before the first table was read:
  imported  from scoreboard/tools/track_width_readings.py, not copied: read_board (its two resolvers netmap and
            net_of for the old board form), join() by pad, load_given(), given_width(), fixture_of(), TOL (0.001 mm).
  input     dev suites (dev = dev-v1, dev-v2): the path rule of eval.suites.build.materialize, read only
            (build.OUT/<manifest suite>/<id>/input.kicad_pcb and the input.kicad_pro beside it; make_case is never
            called), accepted when build.file_hashes(input) equals the manifest's input_sha256.
            place suites: the path rule of eval.place_suite.one_board (<boards_root>/<id>/input.kicad_pcb and
            input.kicad_pro), accepted when both sha256 equal the manifest's (the test of place_suite.changed_files).
            A missing input = INPUT-MISSING, another hash = INPUT-HASH: the board is named and not tabled.
  reference, the first that applies:
            DESIGNER         track_width_readings.fixture_of(id) exists (runs/fixtures/<id>/raw.kicad_pcb, else the
                             id after "__").
            PLANTED          a dev-suite board of a family that starts with "synth" whose manifest entry has
                             "reference" true: materialize's reference (build.OUT/<suite>/<id>/reference.kicad_pcb),
                             accepted when build.file_hashes equals reference_sha256. Counted apart.
            SUITE-REFERENCE  any other board whose suite stores a reference file (dev: as PLANTED, the KiCad resave
                             of the routed source; place: <boards_root>/<id>/reference.kicad_pcb with the manifest's
                             sha256). Counted apart and named.
            NO-REFERENCE     none of these files (named). REFERENCE-HASH: the suite's file has another hash (named,
                             read as no reference). REFERENCE-PARSE: the file does not parse (named, no reference).
  net       a net of the suite's input board with at least one pad key (footprint reference + pad number; the
            readings tool's key rule). Nets with pads but no key are counted (no_key_nets), not tabled.
  join      track_width_readings.join(input board, reference board): by pad.
  piece     a segment or arc of the reference board with a width (vias are no pieces).
  limit_board  the narrowest piece anywhere on the reference board (letter 1A).
  limit_net    the narrowest piece of the joined reference net: source NET. A joined net without a piece, or a net
            that does not join: limit_board, source BOARD (the fall-back of letter 1B). A reference without any
            piece, or no reference: no limit, source NONE.
  given     the class width of the suite's INPUT project file for the net (given_width: assignment, pattern,
            Default). No readable project file or no width: NO-GIVEN.
  direction (letter 1B) RAISE when given < limit_net - TOL, LOWER when given > limit_net + TOL, else SAME;
            NO-LIMIT with source NONE; NO-GIVEN without a given width. RAISE-1A: given < limit_board - TOL.
  a board CHANGES (4C with 1B) when at least one net reads RAISE or LOWER (RAISE-ONLY, LOWER-ONLY or BOTH);
            CHANGES-1A when at least one net reads RAISE-1A; otherwise its rule file would stay as it is (STAYS,
            with why: all_same, no_limit, or mixed).
  FALL-BACK-ONLY  a count added after the first table was read (summary.json only; no rule above and no table
            column changed, both tables keep their sha256): a changing board on which no net with source NET
            reads RAISE or LOWER, so that it changes only through limits the designer did not draw on that net.
  UNDER-MIN limit_net < the input project file's min_track_width - TOL (4C would name a class width that today's
            width check flags). UNDER-FLOOR, an extra count for the same purpose: limit_net below
            max(that minimum, eval.metrics.MIN_TRACK_MM) - TOL, the floor eval.metrics.width_floor returns.
            Both are counted and named; nothing is done about them.
  CONTROL b the reference as "ours": pieces of the reference board narrower than their own net's limit_net when
            the reference is tabled against itself (a piece on a net without a pad key: against limit_board).
            Must read 0 on every board.

    uv run python scoreboard/tools/track_width_limits.py --cfg <cfg.json> --out <dir> [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import track_width_readings as M  # noqa: E402
from eval.metrics import MIN_TRACK_MM  # noqa: E402
from eval.suites import build  # noqa: E402

TOL = M.TOL
LIMIT_COLS = ("suite", "board", "net", "reference_net", "limit_net", "source", "limit_board", "given", "direction",
              "raise_1a", "under_min", "under_floor")
BOARD_COLS = ("suite", "board", "reference_kind", "nets", "joined", "source_net", "source_board", "source_none",
              "RAISE", "LOWER", "SAME", "RAISE-1A", "UNDER-MIN", "distinct_limit_widths", "changes", "changes_1a",
              "NO-GIVEN", "UNDER-FLOOR", "no_key_nets", "reference_pieces", "status")
DIRECTIONS = ("RAISE", "LOWER", "SAME", "NO-LIMIT", "NO-GIVEN")


def sha(path) -> str | None:
    p = Path(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def num(x) -> str:
    return "" if x is None else format(round(float(x), 6), "g")


def direction_of(given, limit) -> str:
    if limit is None:
        return "NO-LIMIT"
    if given is None:
        return "NO-GIVEN"
    if given < limit - TOL:
        return "RAISE"
    return "LOWER" if given > limit + TOL else "SAME"


def limits(inp, ref, given: dict | None) -> list[tuple]:
    """One board's rows: (net, reference_net, limit_net, source, limit_board, given, direction, raise_1a,
    under_min, under_floor), one for every input net with a pad key, by the RULES of the head."""
    nets = sorted({n for n in inp.key_net.values() if n})
    joined, ref_w, limit_board = {}, defaultdict(list), None
    if ref is not None:
        joined, _ = M.join(inp, ref)
        for p in ref.pieces:
            ref_w[p.net].append(p.width)
        limit_board = min((p.width for p in ref.pieces), default=None)
    stated = None
    if given is not None:
        try:
            stated = float(given.get("min_track_width"))
        except (TypeError, ValueError):
            stated = None
    rows = []
    for net in nets:
        d = joined.get(net, "")
        if limit_board is None:
            lim, src = None, "NONE"
        elif d and ref_w.get(d):
            lim, src = min(ref_w[d]), "NET"
        else:
            lim, src = limit_board, "BOARD"
        g = M.given_width(given, net) if given is not None else None
        rows.append((net, d, lim, src, limit_board, g, direction_of(g, lim),
                     g is not None and limit_board is not None and g < limit_board - TOL,
                     lim is not None and stated is not None and lim < stated - TOL,
                     lim is not None and lim < max(stated or 0.0, MIN_TRACK_MM) - TOL))
    return rows


def self_narrower(ref) -> int:
    """CONTROL b: pieces of the reference narrower than their own net's limit when it is tabled against itself."""
    lim = {r[0]: r[2] for r in limits(ref, ref, None)}
    board = min((p.width for p in ref.pieces), default=None)
    return sum(1 for p in ref.pieces if p.width < (lim[p.net] if lim.get(p.net) is not None else board) - TOL)


def board_counts(rows: list[tuple]) -> dict:
    d = Counter(r[6] for r in rows)
    src = Counter(r[3] for r in rows)
    if d["RAISE"] and d["LOWER"]:
        changes = "BOTH"
    elif d["RAISE"]:
        changes = "RAISE-ONLY"
    elif d["LOWER"]:
        changes = "LOWER-ONLY"
    else:
        changes = "STAYS"
    why = ""
    if changes == "STAYS":
        why = "all_same" if rows and d["SAME"] == len(rows) else "no_limit" if rows and d["NO-LIMIT"] == len(rows) else "mixed"
    return {"nets": len(rows), "joined": sum(1 for r in rows if r[1]),
            "source_net": src["NET"], "source_board": src["BOARD"], "source_none": src["NONE"],
            **{k: d[k] for k in DIRECTIONS}, "RAISE-1A": sum(1 for r in rows if r[7]),
            "UNDER-MIN": sum(1 for r in rows if r[8]), "UNDER-FLOOR": sum(1 for r in rows if r[9]),
            "distinct_limit_widths": len({M.wkey(r[2]) for r in rows if r[2] is not None}),
            "changes": changes, "stays_why": why, "changes_1a": any(r[7] for r in rows),
            "net_source_change": any(r[3] == "NET" and r[6] in ("RAISE", "LOWER") for r in rows)}


def reference_of(board: str, suite_ref, suite_ref_ok: bool, planted: bool) -> tuple[str | None, str]:
    fx = M.fixture_of(board)
    if fx.exists():
        return str(fx), "DESIGNER"
    if suite_ref is None or not Path(suite_ref).exists():
        return None, "NO-REFERENCE"
    if not suite_ref_ok:
        return None, "REFERENCE-HASH"
    return str(suite_ref), "PLANTED" if planted else "SUITE-REFERENCE"


def tasks_of(cfg: dict) -> list[dict]:
    """One task a suite board: the input and reference paths by the RULES. Hashes files, opens no board."""
    tasks = []
    for s in cfg["suites"]:
        mpath = ROOT / s["manifest"]
        if s["layout"] == "dev":
            m = build.load(str(mpath))
            root = Path(s["root"]) if s.get("root") else build.OUT / m["suite"]
            for b in m["boards"]:
                d = root / b["id"]
                inp, ref = d / "input.kicad_pcb", d / "reference.kicad_pcb"
                status = "INPUT-MISSING" if not inp.exists() else \
                    "ok" if build.file_hashes(inp) == b["input_sha256"] else "INPUT-HASH"
                has = bool(b.get("reference", True))
                ok = has and ref.exists() and build.file_hashes(ref) == b["reference_sha256"]
                rp, kind = reference_of(b["id"], ref if has else None, ok, str(b.get("family", "")).startswith("synth"))
                tasks.append({"suite": s["name"], "board": b["id"], "input": str(inp), "status": status,
                              "pro": str(inp.with_suffix(".kicad_pro")), "ref": rp, "kind": kind})
        else:
            m = json.loads(mpath.read_text())
            root = Path(s["root"]) if s.get("root") else ROOT / m["boards_root"]
            for b in m["boards"]:
                d, want = root / b["id"], b.get("sha256") or {}
                inp, pro, ref = d / "input.kicad_pcb", d / "input.kicad_pro", d / "reference.kicad_pcb"
                status = "INPUT-MISSING" if not inp.exists() else \
                    "ok" if (sha(inp), sha(pro)) == (want.get("input.kicad_pcb"), want.get("input.kicad_pro")) \
                    else "INPUT-HASH"
                rp, kind = reference_of(b["id"], ref, ref.exists() and sha(ref) == want.get("reference.kicad_pcb"), False)
                tasks.append({"suite": s["name"], "board": b["id"], "input": str(inp), "status": status,
                              "pro": str(pro), "ref": rp, "kind": kind})
    return tasks


def _one(t: dict) -> dict:
    """One board. Never raises; a failure is a named status."""
    out = {"suite": t["suite"], "board": t["board"], "kind": t["kind"], "status": t["status"], "rows": [],
           "self_narrower": None, "reference_pieces": None, "no_key_nets": None, "given_readable": None,
           "input_pro_sha256": sha(t["pro"])}
    if t["status"] != "ok":
        return out
    try:
        inp = M.read_board(t["input"])
    except Exception as e:  # noqa: BLE001 - a board that does not parse is counted and named
        out["status"] = f"INPUT-PARSE:{type(e).__name__}"
        return out
    ref = None
    if t["ref"]:
        try:
            ref = M.read_board(t["ref"])
        except Exception as e:  # noqa: BLE001
            out["kind"] = "REFERENCE-PARSE"
            out["note"] = type(e).__name__
    given = M.load_given(t["pro"])
    out["rows"] = limits(inp, ref, given)
    keyed = {r[0] for r in out["rows"]}
    out.update(given_readable=given is not None, no_key_nets=sum(1 for n in inp.pads_on_net if n and n not in keyed),
               reference_pieces=len(ref.pieces) if ref is not None else None,
               self_narrower=self_narrower(ref) if ref is not None else None,
               reference_bad_width_pieces=ref.bad_width_pieces if ref is not None else None)
    return out


def tables(results: list[dict]) -> tuple[str, str]:
    lim, brd = ["\t".join(LIMIT_COLS)], ["\t".join(BOARD_COLS)]
    for r in results:
        for net, d, l, src, lb, g, direction, r1a, um, uf in r["rows"]:
            lim.append("\t".join((r["suite"], r["board"], net, d, num(l), src, num(lb), num(g), direction,
                                  str(int(r1a)), str(int(um)), str(int(uf)))))
        c = board_counts(r["rows"])
        ch = c["changes"] if c["changes"] != "STAYS" else f"STAYS:{c['stays_why']}"
        vals = {**c, "suite": r["suite"], "board": r["board"], "reference_kind": r["kind"], "changes": ch,
                "changes_1a": int(c["changes_1a"]), "no_key_nets": r["no_key_nets"],
                "reference_pieces": r["reference_pieces"], "status": r["status"]}
        brd.append("\t".join("" if vals[k] is None else str(vals[k]) for k in BOARD_COLS))
    return "\n".join(lim) + "\n", "\n".join(brd) + "\n"


def summarize(results: list[dict]) -> dict:
    out = {}
    for suite in dict.fromkeys(r["suite"] for r in results):
        rs = [r for r in results if r["suite"] == suite]
        ok = [r for r in rs if r["status"] == "ok"]
        cs = {r["board"]: board_counts(r["rows"]) for r in ok}
        kinds = Counter(r["kind"] for r in rs)
        changing = [b for b, c in cs.items() if c["changes"] != "STAYS"]
        s = {"boards": len(rs), "tabled": len(ok),
             "not_tabled": {r["board"]: r["status"] for r in rs if r["status"] != "ok"},
             "reference_kind": dict(sorted(kinds.items())),
             "reference_kind_names": {k: sorted(r["board"] for r in rs if r["kind"] == k)
                                      for k in sorted(kinds) if k not in ("DESIGNER", "PLANTED")},
             "reference_without_pieces": sorted(r["board"] for r in ok if r["reference_pieces"] == 0),
             "project_file_unreadable": sorted(r["board"] for r in ok if not r["given_readable"]),
             "nets": sum(c["nets"] for c in cs.values()), "joined": sum(c["joined"] for c in cs.values()),
             "no_key_nets": sum(r["no_key_nets"] or 0 for r in ok),
             "source": {k: sum(c[f"source_{k.lower()}"] for c in cs.values()) for k in ("NET", "BOARD", "NONE")},
             "direction": {k: sum(c[k] for c in cs.values()) for k in DIRECTIONS},
             "raise_1a_nets": sum(c["RAISE-1A"] for c in cs.values()),
             "under_min_nets": sum(c["UNDER-MIN"] for c in cs.values()),
             "under_min_boards": sorted(b for b, c in cs.items() if c["UNDER-MIN"]),
             "under_floor_nets": sum(c["UNDER-FLOOR"] for c in cs.values()),
             "under_floor_boards": sorted(b for b, c in cs.items() if c["UNDER-FLOOR"]),
             "changes": dict(sorted(Counter(c["changes"] for c in cs.values()).items())),
             "changes_boards": len(changing),
             "changes_fallback_only": sorted(b for b in changing if not cs[b]["net_source_change"]),
             "stays": {b: c["stays_why"] for b, c in sorted(cs.items()) if c["changes"] == "STAYS"},
             "changes_1a_boards": sum(1 for c in cs.values() if c["changes_1a"]),
             "by_kind": {k: {"boards": sum(1 for r in ok if r["kind"] == k),
                             "changes": sum(1 for r in ok if r["kind"] == k and cs[r["board"]]["changes"] != "STAYS"),
                             "changes_1a": sum(1 for r in ok if r["kind"] == k and cs[r["board"]]["changes_1a"])}
                         for k in sorted(kinds)},
             "control_b": {"boards_with_reference": sum(1 for r in ok if r["self_narrower"] is not None),
                           "reference_pieces": sum(r["reference_pieces"] or 0 for r in ok),
                           "pieces_narrower_than_own_limit": sum(r["self_narrower"] or 0 for r in ok),
                           "boards": sorted(r["board"] for r in ok if r["self_narrower"])}}
        s["request_line"] = (f"{suite}: 4C with 1B changes the rule file of {len(changing)} of {len(rs)} boards"
                             f" ({len(ok)} tabled)")
        out[suite] = s
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="count again and compare with the stored tables")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.cfg).read_text())
    out = Path(a.out)
    tasks = tasks_of(cfg)
    if a.workers > 1:
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            results = list(ex.map(_one, tasks, chunksize=4))
    else:
        results = [_one(t) for t in tasks]
    lim, brd = tables(results)
    summary = {"tool": "scoreboard/tools/track_width_limits.py", "label": "informational", "tol_mm": TOL, "cfg": cfg,
               "sha256": {"limits.tsv": hashlib.sha256(lim.encode()).hexdigest(),
                          "boards.tsv": hashlib.sha256(brd.encode()).hexdigest(),
                          "tool": sha(__file__), "track_width_readings.py": sha(M.__file__)},
               "input_pro_sha256": {f"{r['suite']}|{r['board']}": r["input_pro_sha256"] for r in results},
               "suites": summarize(results)}
    summary = json.loads(json.dumps(summary))
    if a.check:
        old = json.loads((out / "summary.json").read_text())
        files_same = all(sha(out / k) == v for k, v in old["sha256"].items() if k.endswith(".tsv"))
        same = old == summary
        print(json.dumps({"check": "counted again", "same_as_stored": same, "stored_files_match_their_sha256": files_same,
                          "differs_in": sorted(k for k in summary if old.get(k) != summary[k])}))
        return 0 if same and files_same else 1
    out.mkdir(parents=True, exist_ok=True)
    (out / "limits.tsv").write_text(lim)
    (out / "boards.tsv").write_text(brd)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    for name, s in summary["suites"].items():
        print(s["request_line"], "| kinds", s["reference_kind"], "| nets", s["nets"], "| 1A boards", s["changes_1a_boards"],
              "| control b", s["control_b"]["pieces_narrower_than_own_limit"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
