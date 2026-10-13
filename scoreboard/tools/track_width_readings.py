#!/usr/bin/env python3
"""Track-width readings on stored routed boards (pcb-r4xs). INFORMATIONAL: scores nothing, reads no tier of a
row, changes no row, routes nothing. It counts what each reading of the human's track-width rule of 2026-10-13
would flag, with the designer's own routed board (runs/fixtures/<id>/raw.kicad_pcb) as the reference.

RULES, fixed in this text before any count was read:
  piece     a segment or arc of a board file as stored (eval.geom.copper), with its (width w). Vias are no pieces.
  TOL       0.001 mm. a is narrower than b when a < b - TOL; two widths are ONE width when they round to the
            same 0.001 mm.
  parser    eval.sexpr and eval.geom. Two resolvers are this tool's own, because eval.geom reads neither old
            form: footprints named (module ...) and net names written without quotes ((net 1 GND)).
  join      by pad: (footprint reference, pad number) -> net, in both boards. No key: an empty pad number, a
            reference "" or "?", or a key that carries two nets inside one board (counted). Our net joins the
            designer net that every one of its keys found in the designer's board names. Nets that do not join
            are counted and named with the reason: no_pad, not_in_reference, split, reference_netless.
  R1-BOARD  our piece narrower than the designer's narrowest piece anywhere on the board.
  R1-NET    our piece narrower than the designer's narrowest piece on the joined net (a joined designer net
            without a piece: no_reference_width, named, not flagged; an unjoined net: named, not flagged).
  R2-NET    our net with two or more widths (pieces counted: those under the net's widest width).
  R2-NECK   the cheap reading of R2-PATH: a group of our pieces of one width on one net, connected through shared
            end points, that meets wider pieces of the same net at two or more different end points, so the width
            goes down and up again on a path through it. A via of the net joins the layers at its point.
            LIMITS: a piece that ends in the middle of another piece is not seen as joined; two pieces that meet
            only through a pad are not joined; a blind via counts as a through via.
  -REL      R2-NET-REL, R2-NECK-REL: the same flag, dropped where our net joins a designer net that reads the
            same flag on the designer's own board (the designer's own neck is the only excuse).
  given     the class track width of the project file beside the routed board (net_settings: assignment, then
            pattern, then Default). GIVEN-WIDER: given above the designer's narrowest on the joined net;
            GIVEN-NARROWER: below it. OURS-WIDER: our narrowest piece on the net above the designer's narrowest.
  connections of a net = pads on the net - 1. The connections on flagged nets over all connections of the board
            is an UPPER BOUND of what reads open if flagged copper stops counting.
  CONTROL   every reading with the designer's board on both sides. R1 must read 0 there.

    uv run python scoreboard/tools/track_width_readings.py --cfg <cfg.json> --out <dir> [--check]
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from eval import geom, sexpr  # noqa: E402
from eval.sexpr import Q  # noqa: E402

TOL = 0.001
READINGS = ("R1-BOARD", "R1-NET", "R2-NET", "R2-NECK", "R2-NET-REL", "R2-NECK-REL")
SIDES = ("OURS-WIDER", "GIVEN-WIDER", "GIVEN-NARROWER")
FIXTURES = ROOT / "runs" / "fixtures"


def wkey(w: float) -> int:
    return int(round(w / TOL))


def netmap(tree) -> dict[int, str]:
    """Net number -> name from the board's net list, quoted or not ((net 1 GND) is the old form)."""
    out = {}
    for n in sexpr.children(tree, "net"):
        args = [a for a in n[1:] if not isinstance(a, list)]
        if len(args) >= 2:
            try:
                out[int(float(args[0]))] = str(args[1])
            except ValueError:
                pass
    return out


def net_of(node, nm) -> str:
    n = sexpr.find(node, "net")
    if n is None:
        return ""
    args = [a for a in n[1:] if not isinstance(a, list)]
    if not args:
        return ""
    if len(args) >= 2:
        return str(args[1])
    if isinstance(args[0], Q):
        return str(args[0])
    try:
        return nm.get(int(float(args[0])), "")
    except ValueError:
        return str(args[0])


@dataclass
class Piece:
    net: str
    width: float
    layer: str
    ends: tuple


@dataclass
class Board:
    pieces: list
    key_net: dict
    pads_on_net: Counter
    via_at: dict
    no_key_pads: int = 0
    ambiguous_keys: int = 0
    bad_width_pieces: int = 0


def read_board(path) -> Board:
    tree = sexpr.parse_file(path)
    nm = netmap(tree)
    key_nets, pads_on_net, no_key = defaultdict(set), Counter(), 0
    for fp in tree[1:]:
        if not isinstance(fp, list) or sexpr.head(fp) not in ("footprint", "module"):
            continue
        ref = geom.ref_of(fp)
        for p in sexpr.children(fp, "pad"):
            net = net_of(p, nm)
            number = str(p[1]) if len(p) > 1 and not isinstance(p[1], list) else ""
            if net:
                pads_on_net[net] += 1
            if ref in ("", "?") or number == "":
                no_key += 1
                continue
            key_nets[(ref, number)].add(net)
    key_net = {k: next(iter(v)) for k, v in key_nets.items() if len(v) == 1}
    pieces, via_at, bad = [], defaultdict(set), 0
    for c in geom.copper(tree):
        net = net_of(c, nm)
        if sexpr.head(c) == "via":
            p = geom.xy(c, "at")
            if p is not None:
                via_at[net].add((round(p[0], 4), round(p[1], 4)))
            continue
        w = sexpr.find(c, "width")
        try:
            width = float(w[1])
        except (TypeError, ValueError, IndexError):
            bad += 1
            continue
        lay = sexpr.find(c, "layer")
        ends = tuple((round(x, 4), round(y, 4)) for x, y in geom.end_points(c))
        pieces.append(Piece(net, width, str(lay[1]) if lay is not None and len(lay) > 1 else "", ends))
    return Board(pieces, key_net, pads_on_net, dict(via_at), no_key, len(key_nets) - len(key_net), bad)


def join(ours: Board, ref: Board) -> tuple[dict, dict]:
    """(our net -> designer net, our net -> the reason it does not join). Every net of ours is in exactly one."""
    keys_of = defaultdict(list)
    for k, net in ours.key_net.items():
        if net:
            keys_of[net].append(k)
    nets = set(keys_of) | {p.net for p in ours.pieces if p.net} | set(ours.pads_on_net)
    joined, unjoined = {}, {}
    for net in sorted(nets):
        ks = keys_of.get(net, [])
        if not ks:
            unjoined[net] = "no_pad"
            continue
        names = {ref.key_net[k] for k in ks if k in ref.key_net}
        if not names:
            unjoined[net] = "not_in_reference"
        elif len(names) > 1:
            unjoined[net] = "split"
        elif names == {""}:
            unjoined[net] = "reference_netless"
        else:
            joined[net] = next(iter(names))
    return joined, unjoined


def necks(pieces: list, via_at: dict) -> dict:
    """net -> the groups (lists of piece indexes) that read as a neck (R2-NECK)."""
    by_net = defaultdict(list)
    for i, p in enumerate(pieces):
        if p.net:
            by_net[p.net].append(i)
    out = {}
    for net, idx in by_net.items():
        if len({wkey(pieces[i].width) for i in idx}) < 2:
            continue
        vias = via_at.get(net, set())
        at = defaultdict(list)
        for i in idx:
            for pt in pieces[i].ends:
                at[(pt, "*") if pt in vias else (pt, pieces[i].layer)].append(i)
        parent = {i: i for i in idx}

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for items in at.values():
            first = {}
            for i in items:
                k = wkey(pieces[i].width)
                if k in first:
                    parent[find(i)] = find(first[k])
                else:
                    first[k] = i
        wider_at = defaultdict(set)
        for node, items in at.items():
            top = max(wkey(pieces[i].width) for i in items)
            for i in items:
                if wkey(pieces[i].width) < top:
                    wider_at[find(i)].add(node)
        groups = defaultdict(list)
        for i in idx:
            groups[find(i)].append(i)
        found = [sorted(g) for r, g in groups.items() if len(wider_at.get(r, ())) >= 2]
        if found:
            out[net] = found
    return out


def load_given(pro_path) -> dict | None:
    try:
        pro = json.loads(Path(pro_path).read_text())
        ns = pro["net_settings"]
        classes = {c["name"]: float(c["track_width"]) for c in ns.get("classes") or [] if "track_width" in c}
        pats = [(p.get("pattern"), p.get("netclass")) for p in ns.get("netclass_patterns") or []]
        rules = ((pro.get("board") or {}).get("design_settings") or {}).get("rules") or {}
        return {"classes": classes, "patterns": pats, "assignments": ns.get("netclass_assignments") or {},
                "min_track_width": rules.get("min_track_width")}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def given_width(given: dict, net: str):
    cls = None
    a = given["assignments"].get(net)
    if isinstance(a, str):
        cls = a
    elif isinstance(a, list) and a:
        cls = a[0]
    if cls is None:
        for pat, c in given["patterns"]:
            if pat == net or (pat and fnmatch.fnmatchcase(net, pat)):
                cls = c
                break
    return given["classes"].get(cls) if cls in given["classes"] else given["classes"].get("Default")


def readings(ours: Board, ref: Board, given: dict | None = None) -> dict:
    joined, unjoined = join(ours, ref)
    ref_w = defaultdict(list)
    for p in ref.pieces:
        ref_w[p.net].append(p.width)
    ref_w = dict(ref_w)
    ref_min = min((p.width for p in ref.pieces), default=None)
    our = defaultdict(list)
    for i, p in enumerate(ours.pieces):
        our[p.net].append(i)
    our = dict(our)
    ref_necks, our_necks = necks(ref.pieces, ref.via_at), necks(ours.pieces, ours.via_at)
    flagged = {r: {} for r in READINGS}
    sides = {s: [] for s in SIDES}
    no_ref_width = []
    for net, idx in our.items():
        ws = [ours.pieces[i].width for i in idx]
        if ref_min is not None:
            n = sum(w < ref_min - TOL for w in ws)
            if n:
                flagged["R1-BOARD"][net] = n
        if not net:
            continue
        d = joined.get(net)
        if d is not None and ref_w.get(d):
            m = min(ref_w[d])
            n = sum(w < m - TOL for w in ws)
            if n:
                flagged["R1-NET"][net] = n
            if min(ws) > m + TOL:
                sides["OURS-WIDER"].append(net)
        elif d is not None:
            no_ref_width.append(net)
        keys = Counter(wkey(w) for w in ws)
        if len(keys) >= 2:
            n = sum(c for k, c in keys.items() if k < max(keys))
            flagged["R2-NET"][net] = n
            if not (d is not None and len({wkey(w) for w in ref_w.get(d, [])}) >= 2):
                flagged["R2-NET-REL"][net] = n
        if net in our_necks:
            n = sum(len(g) for g in our_necks[net])
            flagged["R2-NECK"][net] = n
            if not (d is not None and d in ref_necks):
                flagged["R2-NECK-REL"][net] = n
    if given is not None:
        for net, d in joined.items():
            g = given_width(given, net)
            if g is None or not ref_w.get(d):
                continue
            m = min(ref_w[d])
            if g > m + TOL:
                sides["GIVEN-WIDER"].append(net)
            elif g < m - TOL:
                sides["GIVEN-NARROWER"].append(net)
    conn = {net: max(0, c - 1) for net, c in ours.pads_on_net.items()}
    res = {"pieces": len(ours.pieces), "netless_pieces": len(our.get("", [])), "nets_with_pieces": sum(1 for n in our if n),
           "connections": sum(conn.values()), "joined": len(joined), "unjoined": len(unjoined),
           "unjoined_by_reason": dict(Counter(unjoined.values())),
           "unjoined_with_pieces": sum(1 for n in unjoined if our.get(n)),
           "no_reference_width": len(no_ref_width), "reference_pieces": len(ref.pieces),
           "reference_min_mm": ref_min, "ours_min_mm": min((p.width for p in ours.pieces), default=None),
           "no_key_pads": ours.no_key_pads, "ambiguous_keys": ours.ambiguous_keys,
           "bad_width_pieces": ours.bad_width_pieces,
           "given_default_mm": given["classes"].get("Default") if given else None,
           "stated_min_mm": given.get("min_track_width") if given else None}
    for r in READINGS:
        f = flagged[r]
        res[r] = {"nets": len(f), "pieces": sum(f.values()), "connections": sum(conn.get(n, 0) for n in f)}
    for s in SIDES:
        res[s] = None if (given is None and s != "OURS-WIDER") else \
            {"nets": len(sides[s]), "connections": sum(conn.get(n, 0) for n in sides[s])}
    rows = [(n, joined.get(n, ""), r, c) for r in READINGS for n, c in sorted(flagged[r].items())]
    rows += [(n, "", "unjoined:" + why, len(our.get(n, []))) for n, why in sorted(unjoined.items())]
    rows += [(n, joined[n], "no_reference_width", len(our.get(n, []))) for n in sorted(no_ref_width)]
    rows += [(n, joined.get(n, ""), s, len(our.get(n, []))) for s in SIDES for n in sorted(sides[s])]
    res["_nets"] = rows
    return res


def fixture_of(board: str) -> Path:
    p = FIXTURES / board / "raw.kicad_pcb"
    return p if p.exists() else FIXTURES / board.split("__", 1)[-1] / "raw.kicad_pcb"


def _one(task: dict) -> dict:
    """One board of one suite: the control and every run of the cfg. Never raises; a failure is a named status."""
    out = {"suite": task["suite"], "board": task["board"], "control": None, "runs": {}}
    raw = fixture_of(task["board"])
    if not raw.exists():
        out["status"] = "no_reference"
        return out
    try:
        ref = read_board(raw)
    except Exception as e:  # noqa: BLE001 - a board that does not parse is counted and named
        out["status"] = f"reference_parse_error:{type(e).__name__}"
        return out
    out["status"] = "ok"
    out["control"] = readings(ref, ref)
    for run, routed, sha in task["runs"]:
        routed = Path(routed)
        if not routed.exists():
            out["runs"][run] = {"status": "no_routed_file"}
            continue
        try:
            res = readings(read_board(routed), ref, load_given(routed.with_suffix(".kicad_pro")))
        except Exception as e:  # noqa: BLE001
            out["runs"][run] = {"status": f"parse_error:{type(e).__name__}"}
            continue
        res["status"] = "ok"
        res["sha_ok"] = None if not sha else hashlib.sha256(routed.read_bytes()).hexdigest() == sha
        out["runs"][run] = res
    return out


def tasks_of(cfg: dict) -> list[dict]:
    by = {}
    for src in cfg["sources"]:
        rows_file = ROOT / src["rows"]
        for line in rows_file.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            board = row["board"]
            if src["layout"] == "place":
                routed, sha = rows_file.parent / board / "routed.kicad_pcb", (row.get("sha256") or {}).get("routed")
            else:
                routed, sha = rows_file.parent / board / "s0" / "routed.kicad_pcb", row.get("routed_sha256")
            t = by.setdefault((src["suite"], board), {"suite": src["suite"], "board": board, "runs": []})
            t["runs"].append((src["run"], str(routed), sha))
    return [by[k] for k in sorted(by)]


def summarize(results: list[dict], cfg: dict) -> dict:
    out = {}
    labels = [(s["suite"], s["run"]) for s in cfg["sources"]]
    for suite in sorted({s for s, _ in labels}):
        labels.append((suite, "CONTROL (the designer's board on both sides)"))
    for suite, run in labels:
        rs = [r for r in results if r["suite"] == suite]
        got = {}
        status = Counter()
        for r in rs:
            x = r["control"] if run.startswith("CONTROL") else r["runs"].get(run)
            st = r["status"] if (r["status"] != "ok" or run.startswith("CONTROL")) else (x or {}).get("status", "no_row")
            status[st] += 1
            if st == "ok":
                got[r["board"]] = x
        n = len(got)
        s = {"boards": len(rs), "counted": n, "status": dict(status),
             "not_counted": sorted(r["board"] for r in rs if r["board"] not in got),
             "sha_not_equal": sorted(b for b, x in got.items() if x.get("sha_ok") is False),
             "pieces": sum(x["pieces"] for x in got.values()), "connections": sum(x["connections"] for x in got.values()),
             "nets_joined": sum(x["joined"] for x in got.values()), "nets_unjoined": sum(x["unjoined"] for x in got.values()),
             "nets_unjoined_with_pieces": sum(x["unjoined_with_pieces"] for x in got.values()),
             "boards_with_unjoined_pieces": sorted(b for b, x in got.items() if x["unjoined_with_pieces"]),
             "nets_no_reference_width": sum(x["no_reference_width"] for x in got.values()),
             "boards_reference_without_pieces": sorted(b for b, x in got.items() if not x["reference_pieces"])}
        for k in READINGS + SIDES:
            have = {b: x[k] for b, x in got.items() if x.get(k) is not None}
            hit = sorted(b for b, v in have.items() if v["nets"])
            s[k] = {"boards": len(hit), "of": len(have), "nets": sum(v["nets"] for v in have.values()),
                    "pieces": sum(v.get("pieces", 0) for v in have.values()),
                    "connections": sum(v["connections"] for v in have.values()),
                    "mean_share_upper_bound": round(sum(v["connections"] / got[b]["connections"] for b, v in have.items()
                                                        if got[b]["connections"]) / n, 6) if n else None,
                    "board_names": hit}
        out[f"{suite} | {run}"] = s
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="count again and compare with the stored counts.json")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.cfg).read_text())
    out = Path(a.out)
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        results = list(ex.map(_one, tasks_of(cfg), chunksize=2))
    nets = []
    for r in results:
        for run, x in [("CONTROL", r["control"])] + list(r["runs"].items()):
            for row in (x or {}).pop("_nets", []):
                nets.append((r["suite"], run, r["board"], *row))
    summary = summarize(results, cfg)
    if a.check:
        old = json.loads((out / "counts.json").read_text())["summary"]
        print(json.dumps({"check": "counted again", "same_as_stored": old == json.loads(json.dumps(summary))}))
        return 0 if old == json.loads(json.dumps(summary)) else 1
    out.mkdir(parents=True, exist_ok=True)
    (out / "counts.json").write_text(json.dumps({"tool": "scoreboard/tools/track_width_readings.py", "tol_mm": TOL,
                                                 "cfg": cfg, "summary": summary, "boards": results}, indent=1))
    with (out / "nets.tsv").open("w") as f:
        f.write("suite\trun\tboard\tnet\tdesigner_net\tkind\tpieces\n")
        f.writelines("\t".join(str(v) for v in row) + "\n" for row in nets)
    for label, s in summary.items():
        print(label, f"counted {s['counted']}/{s['boards']}", "sha!=", len(s["sha_not_equal"]),
              " ".join(f"{k}={s[k]['boards']}b/{s[k]['nets']}n/{s[k]['pieces']}p" for k in READINGS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
