"""Track-width limits from the designer's board (e8; comms/rfc/2026-10-13-track-width-rule.md, answers 2A 3C 4C).

Two halves. The GENERATOR runs once per suite board, at suite-build time, and is the only code that opens the
designer's routed board: it writes the limits into a copy of the input's project file and the designer's neck nets
into a file beside it. The READERS serve eval.metrics, which never sees the designer's board.

RULES
  piece     a segment or arc with a width. Vias are no pieces. TOL = 0.001 mm: a is narrower than b when
            a < b - TOL; two widths are one width when they round to the same 0.001 mm.
  reader    read_board() reads both board forms: footprints named (module ...) and net names without quotes
            ((net 1 GND)) are the old form that eval.geom's net helpers do not read.
  join      by pad: (footprint reference, pad number) -> net in both boards. No key: an empty pad number, a
            reference "" or "?", or a key that carries two nets inside one board. A net of the input joins the
            designer net that every one of its keys found in the designer's board names.
  limit     of the board: the designer's narrowest piece anywhere. Of a net (every input net with a pad key): the
            narrowest piece of the joined designer net (source NET); a joined net without a piece or a net that
            does not join: the board's limit (source BOARD). A designer's board without a piece: no limit, the
            project file stays as it is.
  neck      a group of pieces of one width on one net, connected through shared end points, that meets wider
            pieces of the same net at two or more different end points. A via of the net joins the layers at its
            point. Not seen: a piece that ends in the middle of another piece; pieces that meet only through a pad;
            a blind via counts as a through via.
  effective width of a net in a project file, as KiCad 9.0.8 reads it (checked against the DSN it exports,
            runs/referee/pcb-n0h7/s2/): the net's classes are Default plus every class named for it by
            netclass_assignments or by a matching netclass_patterns entry; they are ordered by "priority", the
            lower number first, Default WITH ITS OWN STORED PRIORITY (-1 in project files that pcbnew wrote for an
            old board: there Default outranks every class of priority 0 or more); at equal priority a named
            class comes before Default, then by name; the first class in that order that has a track_width gives
            the width.
  written   (4C, raising and lowering) for every net whose effective width differs from its limit by more than
            TOL: one pattern (the net's name with regex characters escaped), put before the existing patterns,
            naming the class "eval-width-<limit in mm, 3 decimals>". Such a class holds only name, priority, the
            two colour keys KiCad adds on a save, and track_width, so every other parameter of the net stays what
            it was; its priority is one below the lowest priority in the file (Default's included).
            When a class is added, the classes list is written in the order a pcbnew save gives it (Default
            first, the others by name in code-point order), so that a candidate's saved copy of the file equals
            the input's in T0, which compares the list position by position.
            rules.min_track_width = the board's limit when it differs by more than TOL. Nothing to write: the
            output is a byte copy of the input's file.
  necks file  <input stem>.necks.json beside the input: {"neck_nets": [...]}, the input's nets whose joined
            designer net has a neck on the designer's board (the only excuse for a neck, 3C). Without that file
            the neck check is off for the board (eval.metrics records it).

    python3 -m eval.widths <input.kicad_pcb> <designer.kicad_pcb> <out.kicad_pro> <out.necks.json>
"""
from __future__ import annotations

import fnmatch
import json
import re
import shutil
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from eval import geom, sexpr
from eval.sexpr import Q

TOL = 0.001
CLASS_PREFIX = "eval-width-"
NECKS_SUFFIX = ".necks.json"
NO_PRIORITY = 2147483647
COLOR = "rgba(0, 0, 0, 0.000)"
_REGEX_CHARS = set("\\.^$*+?()[]{}|")


def wkey(w: float) -> int:
    return int(round(w / TOL))


def netmap(tree) -> dict[int, str]:
    """Net number -> name from the board's net list, quoted or not."""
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
    uuid: str | None = None
    given: bool = False  # came with the input board (never flagged)


@dataclass
class Board:
    pieces: list
    key_net: dict
    pads_on_net: Counter
    via_at: dict
    bad_width_pieces: int = 0


def piece_of(c, net: str) -> Piece | None:
    """The piece of a segment or arc node; None when it has no readable width."""
    w = sexpr.find(c, "width")
    try:
        width = float(w[1])
    except (TypeError, ValueError, IndexError):
        return None
    lay = sexpr.find(c, "layer")
    ends = tuple((round(x, 4), round(y, 4)) for x, y in geom.end_points(c))
    return Piece(net, width, str(lay[1]) if lay is not None and len(lay) > 1 else "", ends, geom.uuid_of(c))


def read_board(path) -> Board:
    return board_of(sexpr.parse_file(path))


def board_of(tree) -> Board:
    nm = netmap(tree)
    key_nets, pads_on_net = defaultdict(set), Counter()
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
        pc = piece_of(c, net)
        if pc is None:
            bad += 1
        else:
            pieces.append(pc)
    return Board(pieces, key_net, pads_on_net, dict(via_at), bad)


def join(ours: Board, ref: Board) -> dict:
    """Our net -> the designer net it joins (nets that do not join are left out)."""
    keys_of = defaultdict(list)
    for k, net in ours.key_net.items():
        if net:
            keys_of[net].append(k)
    joined = {}
    for net, ks in keys_of.items():
        names = {ref.key_net[k] for k in ks if k in ref.key_net}
        if len(names) == 1 and names != {""}:
            joined[net] = next(iter(names))
    return joined


def necks(pieces: list, via_at: dict) -> dict:
    """net -> the groups (lists of piece indexes) that read as a neck."""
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


def limits(inp: Board, ref: Board) -> dict:
    """{"board": limit or None, "nets": {net: [limit, source, designer net]}, "neck_nets": [...]} by the RULES."""
    joined = join(inp, ref)
    ref_w = defaultdict(list)
    for p in ref.pieces:
        ref_w[p.net].append(p.width)
    board = min((p.width for p in ref.pieces), default=None)
    ref_necks = necks(ref.pieces, ref.via_at)
    nets = {}
    for net in sorted({n for n in inp.key_net.values() if n}):
        d = joined.get(net, "")
        if board is None:
            nets[net] = [None, "NONE", d]
        elif d and ref_w.get(d):
            nets[net] = [min(ref_w[d]), "NET", d]
        else:
            nets[net] = [board, "BOARD", d]
    return {"board": board, "nets": nets,
            "neck_nets": sorted(n for n in nets if joined.get(n) in ref_necks)}


# ---------------------------------------------------------------- the project file

def _priority(c: dict) -> int:
    try:
        return int(c.get("priority", NO_PRIORITY))
    except (TypeError, ValueError):
        return NO_PRIORITY


def _matches(pattern, net: str) -> bool:
    if not isinstance(pattern, str) or not pattern:
        return False
    if pattern == net or fnmatch.fnmatchcase(net, pattern):
        return True
    try:
        return re.fullmatch(pattern, net) is not None
    except re.error:
        return False


def classes_of(pro: dict, net: str) -> list[dict]:
    """The net's classes in KiCad's order (RULES, effective width)."""
    ns = pro.get("net_settings") or {}
    by = {c.get("name"): c for c in ns.get("classes") or [] if isinstance(c, dict)}
    a = (ns.get("netclass_assignments") or {}).get(net)
    names = [a] if isinstance(a, str) else list(a or [])
    names += [p.get("netclass") for p in ns.get("netclass_patterns") or []
              if isinstance(p, dict) and _matches(p.get("pattern"), net)]
    names.append("Default")
    return sorted((by[n] for n in dict.fromkeys(names) if n in by),
                  key=lambda c: (_priority(c), c.get("name") == "Default", str(c.get("name"))))


def effective_width(pro: dict, net: str) -> float | None:
    for c in classes_of(pro, net):
        w = c.get("track_width")
        if isinstance(w, (int, float)) and not isinstance(w, bool):
            return float(w)
    return None


def pattern_for(net: str) -> str:
    return "".join("\\" + ch if ch in _REGEX_CHARS else ch for ch in net)


def saved_order(classes: list) -> list:
    """The classes list in the order a pcbnew save writes it (RULES, written)."""
    named = [c for c in classes if isinstance(c, dict)]
    return (sorted(named, key=lambda c: (c.get("name") != "Default", str(c.get("name"))))
            + [c for c in classes if not isinstance(c, dict)])


def write_limits(pro: dict, lim: dict) -> dict:
    """Write `lim` (limits()) into the project dict in place, by the RULES. Returns what was written."""
    ns = pro.setdefault("net_settings", {})
    classes = ns.setdefault("classes", [])
    todo = {net: v[0] for net, v in lim["nets"].items()
            if v[0] is not None and (effective_width(pro, net) is None or abs(effective_width(pro, net) - v[0]) > TOL)}
    added = []
    if todo:
        prio = min([_priority(c) for c in classes if isinstance(c, dict)] or [0]) - 1
        have = {c.get("name") for c in classes if isinstance(c, dict)}
        pats = []
        for net in sorted(todo):
            name = f"{CLASS_PREFIX}{todo[net]:.3f}"
            if name not in have:
                have.add(name)
                added.append(name)
                classes.append({"name": name, "pcb_color": COLOR, "priority": prio, "schematic_color": COLOR,
                                "track_width": round(todo[net], 6)})
            pats.append({"netclass": name, "pattern": pattern_for(net)})
        ns["netclass_patterns"] = pats + list(ns.get("netclass_patterns") or [])
        if added:
            classes[:] = saved_order(classes)
    min_changed = False
    if lim["board"] is not None:
        rules = pro.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})
        try:
            cur = float(rules.get("min_track_width"))
        except (TypeError, ValueError):
            cur = None
        if cur is None or abs(cur - lim["board"]) > TOL:
            rules["min_track_width"] = round(lim["board"], 6)
            min_changed = True
    return {"nets_written": len(todo), "classes_added": added, "min_changed": min_changed}


def generate(input_pcb, input_pro, designer_pcb, out_pro, out_necks) -> dict:
    """One suite board: read the designer's board, write the project file and the necks file. Fails loudly on a
    board or project file it cannot read (no silent fall-back)."""
    inp, ref = read_board(input_pcb), read_board(designer_pcb)
    lim = limits(inp, ref)
    pro = json.loads(Path(input_pro).read_text())
    wrote = write_limits(pro, lim)
    changed = bool(wrote["nets_written"] or wrote["min_changed"])
    if changed:
        Path(out_pro).write_text(json.dumps(pro, indent=2) + "\n")
    elif Path(out_pro).resolve() != Path(input_pro).resolve():
        shutil.copyfile(input_pro, out_pro)
    Path(out_necks).write_text(json.dumps({"neck_nets": lim["neck_nets"]}, indent=1) + "\n")
    wrong = [n for n, v in lim["nets"].items() if v[0] is not None and abs((effective_width(pro, n) or 0.0) - v[0]) > TOL]
    if wrong:
        raise ValueError(f"written widths do not read back on {len(wrong)} nets, first {wrong[:3]}")
    return {"changed": changed, "limit_board": lim["board"], "nets": len(lim["nets"]),
            "source": dict(Counter(v[1] for v in lim["nets"].values())), "neck_nets": len(lim["neck_nets"]),
            "designer_pieces": len(ref.pieces), **wrote, "classes_added": len(wrote["classes_added"])}


# ---------------------------------------------------------------- readers for eval.metrics

def net_floor(input_board):
    """net -> the effective class width of the INPUT's project file (mm), as a function; None if unreadable."""
    try:
        pro = json.loads(Path(input_board).with_suffix(".kicad_pro").read_text())
        if not isinstance(pro, dict):
            return None
    except (OSError, ValueError):
        return None
    cache: dict[str, float | None] = {}

    def floor(net: str):
        if net not in cache:
            try:
                cache[net] = effective_width(pro, net)
            except (TypeError, AttributeError, ValueError):
                cache[net] = None
        return cache[net]

    return floor


def neck_exempt(input_board) -> frozenset | None:
    """The input's necks file: the nets on which a neck is excused. None = no such file, the neck check is off.
    A file that is there and unreadable raises ValueError (the board scores as an error, never as unchecked)."""
    p = Path(input_board).with_suffix(NECKS_SUFFIX)
    if not p.is_file():
        return None
    nets = json.loads(p.read_text())["neck_nets"]
    if not isinstance(nets, list):
        raise ValueError(f"{p.name}: neck_nets is not a list")
    return frozenset(str(n) for n in nets)


if __name__ == "__main__":
    import sys

    print(json.dumps(generate(*sys.argv[1:6])))
