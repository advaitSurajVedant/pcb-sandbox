"""T0 integrity: the routed board equals the input except tracks, vias and zone fills.

compare(input_board, routed_board) -> {"ok": bool, "diffs": [...], "n_diffs": int, "info": [...]}

Both boards are parsed (eval/sexpr.py) and canonicalized, so formatting, net numbering and KiCad 9 vs 10 net
syntax ((net 3 "GND") vs (net "GND")) do not matter. Numbers compare with tolerance TOL (mm, and degrees for
rotations). Ignored: segment, arc, via, generated (tuning patterns), zone filled_polygon/fill_segments and
the zone fill flag, track uuids inside groups, file version/generator. Everything else must match, plus the
same-stem .kicad_pro (board.design_settings, net_settings, text_variables) and .kicad_dru when present.
Extra checks on the ignored copper: tracks/vias may only use nets of the input board, and every zone fill must
lie on its zone's layers and inside its zone outline (stored fills count for DRC connectivity; kicad-cli
9.0.8 does not refill zones).
e11: a zone the input lacks is judged by the pour rule (eval/pours.py) instead of counting as "added in routed":
it passes (no diff, an info line, a record in the result's "added_zones") or gives one zone diff with the reason.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from . import pours, sexpr
from .sexpr import Q

TOL = 1e-6
FILL_TOL = 1e-3  # mm; containment slack for zone fill points vs zone outline
MAX_DIFFS = 200
TRACK_KINDS = {"segment", "arc", "via"}
IGNORED_TOP = TRACK_KINDS | {"generated"}
HEADER_INFO = {"version", "generator", "generator_version"}
ZONE_FILL_KINDS = {"filled_polygon", "fill_segments", "filled_segments"}
PRO_KEYS = (("board", "design_settings"), ("net_settings",), ("text_variables",))
_NUM = re.compile(r"^[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?$")


# ---------------------------------------------------------------- canonical form
# Canonical nodes are tuples. Atoms: ("n", float) number, ("s", str) quoted string, ("k", str) bare keyword.
# A resolved net reference becomes ("net", ("s", name)) whatever the source syntax was.

def _atom(a):
    if isinstance(a, Q):
        return ("s", str(a))
    if _NUM.match(a):
        return ("n", float(a))
    return ("k", str(a))


def _is_atom(c) -> bool:
    return isinstance(c, tuple) and len(c) == 2 and c[0] in ("n", "s", "k") and not isinstance(c[1], tuple)


def _net_name(node, netmap) -> str | None:
    """Resolve (net 3 "GND"), (net 3), (net "GND") to a name."""
    args = [a for a in node[1:] if not isinstance(a, list)]
    for a in args:
        if isinstance(a, Q):
            return str(a)
    if args and _NUM.match(args[0]):
        return netmap.get(int(float(args[0])), f"<netcode {args[0]}>")
    return None


def canon(node, netmap):
    if not isinstance(node, list):
        return _atom(node)
    h = sexpr.head(node)
    if h == "net":
        name = _net_name(node, netmap)
        if name is not None:
            return ("net", ("s", name))
    if h == "zone":
        node = _zone_strip(node)
    kids = [canon(c, netmap) for c in node]
    if h == "at" and len(kids) == 3:  # KiCad omits a zero rotation
        kids.append(("n", 0.0))
    return tuple(kids)


def _zone_strip(z):
    """Zone without fill data; (net_name X) folded into the net reference."""
    out = []
    has_net = any(sexpr.head(c) == "net" for c in z[1:])
    for c in z:
        h = sexpr.head(c)
        if h in ZONE_FILL_KINDS:
            continue
        if h == "net_name":
            if has_net:
                continue
            c = ["net", Q(sexpr.atom(c) or "")]
        if h == "fill":
            c = [a for a in c if a not in ("yes", "no")]  # fill state flag: refilling may flip it
        out.append(c)
    return out


def _eq(a, b) -> bool:
    if a is b:
        return True
    if _is_atom(a) and _is_atom(b):
        if a[0] == "n" and b[0] == "n":
            return abs(a[1] - b[1]) <= TOL
        return a == b
    if isinstance(a, tuple) and isinstance(b, tuple) and not _is_atom(a) and not _is_atom(b):
        return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    return False


def _short(c, n: int = 160) -> str:
    def s(x):
        if _is_atom(x):
            v = x[1]
            if x[0] == "n":
                return f"{v:g}"
            return f'"{v}"' if x[0] == "s" else str(v)
        if isinstance(x, tuple) and x and x[0] == "net" and len(x) == 2 and _is_atom(x[1]):
            return f'(net "{x[1][1]}")'
        return "(" + " ".join(s(y) for y in x) + ")"
    t = s(c)
    return t if len(t) <= n else t[: n - 3] + "..."


def _ckey(c) -> str:
    if isinstance(c, tuple) and c and _is_atom(c[0]):
        return str(c[0][1])
    if isinstance(c, tuple) and c and c[0] == "net":
        return "net"
    return "?"


def _diff_nodes(a, b, path: str, out: list, cap: int = 8):
    """Append human-readable differences between canonical nodes a and b (at most `cap`)."""
    if len(out) >= cap or _eq(a, b):
        return
    if (isinstance(a, tuple) and isinstance(b, tuple) and not _is_atom(a) and not _is_atom(b)
            and a and b and _ckey(a) == _ckey(b)):
        if len(a) == len(b):
            for i, (x, y) in enumerate(zip(a, b)):
                if not _eq(x, y):
                    _diff_nodes(x, y, f"{path}/{_ckey(x) if not _is_atom(x) else i}", out, cap)
            return
        ca = Counter(_ckey(x) for x in a[1:] if not _is_atom(x))
        cb = Counter(_ckey(x) for x in b[1:] if not _is_atom(x))
        if ca != cb:
            delta = {k: f"{ca.get(k, 0)}->{cb.get(k, 0)}" for k in sorted(set(ca) | set(cb)) if ca.get(k) != cb.get(k)}
            out.append({"path": path, "what": "children differ", "count": delta})
            return
    out.append({"path": path, "input": _short(a), "routed": _short(b)})


# ---------------------------------------------------------------- board model

def _uuid_of(node) -> str | None:
    for k in ("uuid", "tstamp"):
        c = sexpr.find(node, k)
        if c is not None and len(c) > 1:
            return str(c[1])
    return None


def _ref_of(fp) -> str:
    for p in sexpr.children(fp, "property"):
        if len(p) > 2 and p[1] == "Reference":
            return str(p[2])
    for t in sexpr.children(fp, "fp_text"):
        if len(t) > 2 and t[1] == "reference":
            return str(t[2])
    return "?"


def _layers_of(node) -> list[str]:
    out = []
    for k in ("layer", "layers"):
        c = sexpr.find(node, k)
        if c is not None:
            out += [str(a) for a in c[1:] if not isinstance(a, list)]
    return out


class Board:
    """Parsed board split into the parts integrity compares."""

    def __init__(self, path):
        self.path = Path(path)
        self.tree = sexpr.parse_file(self.path)
        if sexpr.head(self.tree) != "kicad_pcb":
            raise ValueError(f"{path}: not a kicad_pcb file")
        self.netmap: dict[int, str] = {}
        self.nets_declared: set[str] | None = None
        for n in sexpr.children(self.tree, "net"):
            args = [a for a in n[1:] if not isinstance(a, list)]
            name = next((str(a) for a in args if isinstance(a, Q)), None)
            if name is None:
                continue
            if self.nets_declared is None:
                self.nets_declared = set()
            self.nets_declared.add(name)
            if args and not isinstance(args[0], Q) and _NUM.match(args[0]):
                self.netmap[int(float(args[0]))] = name
        self.header = {}
        self.items: dict[str, list] = {}  # key -> parsed top-level item
        self.groups: dict[str, list[str]] = {}  # base key -> keys in file order (more than one: duplicates)
        self.tracks: list[list] = []
        self.zones_raw: dict[str, list] = {}
        self.track_uuids: set[str] = set()
        seen: Counter = Counter()
        for c in self.tree[1:]:
            if not isinstance(c, list):
                continue
            h = sexpr.head(c)
            if h in HEADER_INFO:
                self.header[h] = " ".join(str(a) for a in c[1:])
                continue
            if h in TRACK_KINDS:
                self.tracks.append(c)
                u = _uuid_of(c)
                if u:
                    self.track_uuids.add(u)
                continue
            if h in IGNORED_TOP:
                continue
            if h == "net" and _net_name(c, self.netmap) is not None:
                continue  # compared as a set of names, numbering is free
            key, base = self._key(c, h, seen)
            self.groups.setdefault(base, []).append(key)
            if h == "zone":
                self.zones_raw[key] = c
            self.items[key] = c
        self.nets_used = set()
        for fp in sexpr.children(self.tree, "footprint"):
            for pad in sexpr.children(fp, "pad"):
                n = sexpr.find(pad, "net")
                if n is not None:
                    self.nets_used.add(_net_name(n, self.netmap))
        self.pad_nets = set(self.nets_used) - {None}  # e11: B's used nets without its added zones
        for z in self.zones_raw.values():
            n = sexpr.find(z, "net")
            nn = sexpr.find(z, "net_name")
            name = _net_name(n, self.netmap) if n is not None else (str(nn[1]) if nn is not None else None)
            if name:
                self.nets_used.add(name)
        self.nets_used.discard(None)

    @staticmethod
    def _key(c, h, seen: Counter) -> tuple[str, str]:
        """(key, base): base = kind + reference + uuid (or file position for uuid-less graphics); items that
        share a base get keys "<base> #2", "<base> #3", ... in file order (compare() re-pairs them by content)."""
        u = _uuid_of(c)
        if h == "footprint":
            base = f"footprint {_ref_of(c)} {u or ''}".strip()
        elif u:
            base = f"{h} {u}"
        elif h in ("gr_line", "gr_arc", "gr_circle", "gr_rect", "gr_poly", "gr_curve", "gr_text", "dimension"):
            base = f"{h} @{len(seen)}"  # uuid-less graphics: matched by order
        else:
            base = h
        seen[base] += 1
        return (base if seen[base] == 1 else f"{base} #{seen[base]}"), base

    def canon_items(self, drop_members: set[str]) -> dict[str, tuple]:
        out = {}
        for k, c in self.items.items():
            if sexpr.head(c) == "group":
                c = _strip_group_members(c, drop_members)
            out[k] = canon(c, self.netmap)
        return out


def _strip_group_members(g, drop: set[str]):
    out = []
    for c in g:
        if sexpr.head(c) == "members":
            c = [c[0]] + [m for m in c[1:] if str(m) not in drop]
        out.append(c)
    return out


def _section(key: str, item) -> str:
    h = key.split()[0]
    if h.startswith("gr_") or h in ("dimension", "target", "image"):
        layers = _layers_of(item) if isinstance(item, list) else []
        return "outline" if "Edge.Cuts" in layers else "drawing"
    return {"footprint": "footprint", "zone": "zone", "setup": "rules", "layers": "layers",
            "general": "board", "group": "group"}.get(h, "board")


# ---------------------------------------------------------------- zone fill sanity

def _pts(node) -> list[tuple[float, float]]:
    p = sexpr.find(node, "pts")
    if p is None:
        return []
    return [(float(xy[1]), float(xy[2])) for xy in sexpr.children(p, "xy")]


def _layer_match(spec: str, layer: str) -> bool:
    """KiCad layer specs: exact name, "*.Cu" (any copper), "F&B.Cu" (front and back)."""
    if spec == layer:
        return True
    pre, dot, suf = spec.partition(".")
    if not dot:
        return False
    if pre == "*":
        return layer.endswith("." + suf)
    if "&" in pre:
        return layer in {f"{p}.{suf}" for p in pre.split("&")}
    return False


def _zone_fill_problems(key: str, z) -> list[dict]:
    fills = sexpr.children(z, "filled_polygon")
    if not fills:
        return []
    from shapely.geometry import MultiPoint, Polygon
    from shapely.ops import unary_union

    outlines = [Polygon(pts) for pts in (_pts(p) for p in sexpr.children(z, "polygon")) if len(pts) >= 3]
    zone_layers = set(_layers_of(z))
    probs = []
    if not outlines:
        return [{"section": "zone_fill", "key": key, "what": "zone has fill but no outline"}]
    area = unary_union([o.buffer(0) for o in outlines]).buffer(FILL_TOL)
    for i, f in enumerate(fills):
        fl = _layers_of(f)
        if fl and zone_layers and not all(any(_layer_match(zl, x) for zl in zone_layers) for x in fl):
            probs.append({"section": "zone_fill", "key": key, "what": f"fill {i} on layer {fl} not in zone layers"})
        pts = _pts(f)
        if pts and not area.covers(MultiPoint(pts)):
            probs.append({"section": "zone_fill", "key": key, "what": f"fill {i} extends outside the zone outline"})
    return probs


# ---------------------------------------------------------------- project files

def _num_eq(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= TOL
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_num_eq(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_num_eq(x, y) for x, y in zip(a, b))
    return a == b


def _json_diffs(a, b, path: str, out: list, cap: int = 20):
    if len(out) >= cap or _num_eq(a, b):
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append({"path": f"{path}/{k}", "input": _jshort(a.get(k, "<absent>")),
                            "routed": _jshort(b.get(k, "<absent>"))})
            else:
                _json_diffs(a[k], b[k], f"{path}/{k}", out, cap)
        return
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _json_diffs(x, y, f"{path}/{i}", out, cap)
        return
    out.append({"path": path, "input": _jshort(a), "routed": _jshort(b)})


def _jshort(v, n: int = 160) -> str:
    t = json.dumps(v, sort_keys=True)
    return t if len(t) <= n else t[: n - 3] + "..."


def _pro_view(path: Path) -> dict:
    d = json.loads(path.read_text())
    view = {}
    for keys in PRO_KEYS:
        cur = d
        for k in keys:
            cur = cur.get(k) if isinstance(cur, dict) else None
        view["/".join(keys)] = cur
    return view


def _dru_canon(path: Path):
    lines = [ln for ln in path.read_text().splitlines() if not ln.lstrip().startswith("#")]
    return canon(sexpr.parse("(dru\n" + "\n".join(lines) + "\n)"), {})


def _compare_project(inp: Path, rtd: Path, diffs: list):
    for ext in (".kicad_pro", ".kicad_dru"):
        a, b = inp.with_suffix(ext), rtd.with_suffix(ext)
        if not a.is_file() and not b.is_file():
            continue
        if a.is_file() != b.is_file():
            diffs.append({"section": "rules", "key": ext, "what": "missing in routed" if a.is_file() else "added in routed"})
            continue
        sub: list = []
        try:
            if ext == ".kicad_pro":
                _json_diffs(_pro_view(a), _pro_view(b), ext, sub)
            else:
                _diff_nodes(_dru_canon(a), _dru_canon(b), ext, sub)
        except (ValueError, KeyError) as e:
            sub.append({"path": ext, "what": f"unreadable: {e}"})
        diffs += [{"section": "rules", "key": ext, **d} for d in sub]


# ---------------------------------------------------------------- main entry

def _pair_duplicates(A: Board, B: Board, ca: dict, cb: dict) -> tuple[dict, dict, int]:
    """Re-key the routed items of every duplicate group so they pair with the input's by content (e5).

    Items with the same base key (kind + reference + uuid; KiCad 4 boards have all-zero or repeated footprint
    uuids and repeated references) are told apart only by file order, and KiCad may reorder them when it saves.
    Within such a group each input item takes the first unpaired routed item that equals it exactly (TOL); the
    remaining input and routed items pair in file order, and surplus routed items keep keys the input lacks. So
    the group compares as a multiset: reordering is free, any changed, added or missing item is still a diff.
    Returns (routed canon items, routed raw items, number of items paired out of file order).
    """
    cb2, items2, moved = dict(cb), dict(B.items), 0
    for base in set(A.groups) | set(B.groups):
        ka, kb = A.groups.get(base, []), B.groups.get(base, [])
        if len(ka) < 2 and len(kb) < 2:
            continue
        free, pairs = list(kb), {}
        for a in ka:
            hit = next((b for b in free if _eq(ca[a], cb[b])), None)
            if hit is not None:
                pairs[a] = hit
                free.remove(hit)
        rest_a = [a for a in ka if a not in pairs]
        pairs.update(zip(rest_a, free))
        surplus = free[len(rest_a):]
        for b in kb:
            del cb2[b], items2[b]
        for a, b in pairs.items():
            cb2[a], items2[a] = cb[b], B.items[b]
            moved += a != b
        for k, b in zip([k for k in kb if k not in ka], surplus):
            cb2[k], items2[k] = cb[b], B.items[b]
    return cb2, items2, moved


def compare(input_board, routed_board) -> dict:
    """Return {"ok", "diffs", "n_diffs", "info"}; ok is True only if no diff of any kind was found."""
    inp, rtd = Path(input_board), Path(routed_board)
    diffs: list[dict] = []
    info: list[str] = []
    try:
        A, B = Board(inp), Board(rtd)
    except (OSError, ValueError) as e:
        return {"ok": False, "diffs": [{"section": "parse", "what": str(e)}], "n_diffs": 1, "info": []}
    for k in sorted(set(A.header) | set(B.header)):
        if A.header.get(k) != B.header.get(k):
            info.append(f"{k}: {A.header.get(k)} -> {B.header.get(k)}")

    drop = A.track_uuids | B.track_uuids
    ca, cb = A.canon_items(drop), B.canon_items(drop)
    cb, b_items, repaired = _pair_duplicates(A, B, ca, cb)
    # e11 pour rule (eval/pours.py): a zone the input lacks is judged by the rule, not as "added in routed"; its
    # net is left out of the used-net comparison below (rule (a) judges it, one diff, not two)
    added = {k: b_items[k] for k in cb if k not in ca and sexpr.head(b_items[k]) == "zone"}
    pour = pours.check(A, B, inp, rtd, added) if added else []
    passed = {r["key"]: r for r in pour if r["ok"]}
    b_used = B.nets_used
    if added:
        b_used = B.pad_nets | {pours.zone_net(z, B.netmap) for k, z in b_items.items()
                               if sexpr.head(z) == "zone" and k not in added} - {"", None}

    # nets: names only; numbering may change
    if A.nets_declared is not None and B.nets_declared is not None and A.nets_declared != B.nets_declared:
        diffs.append({"section": "nets", "what": "declared nets differ",
                      "missing": sorted(A.nets_declared - B.nets_declared)[:20],
                      "added": sorted(B.nets_declared - A.nets_declared)[:20]})
    if A.nets_used != b_used:
        diffs.append({"section": "nets", "what": "nets used by pads/zones differ",
                      "missing": sorted(A.nets_used - b_used)[:20],
                      "added": sorted(b_used - A.nets_used)[:20]})

    if repaired:
        info.append(f"{repaired} items that share kind, reference and uuid paired by content, not file order")
    for k in sorted(set(ca) | set(cb)):
        if k not in cb:
            diffs.append({"section": _section(k, A.items[k]), "key": k, "what": "missing in routed"})
        elif k in passed:
            r = passed[k]
            info.append(f"added zone {r['uuid']} on net {r['net']} ({' '.join(r['layers'])}) passes the pour rule")
        elif k in added:
            r = next(x for x in pour if x["key"] == k)
            diffs.append({"section": "zone", "key": k, "what": f"added zone breaks the pour rule: {r['why']}"})
        elif k not in ca:
            diffs.append({"section": _section(k, b_items[k]), "key": k, "what": "added in routed"})
        elif not _eq(ca[k], cb[k]):
            sub: list = []
            _diff_nodes(ca[k], cb[k], k.split()[0], sub)
            diffs += [{"section": _section(k, A.items[k]), "key": k, **d} for d in sub]

    # the ignored copper must still belong to this board
    allowed = (A.nets_declared or set()) | A.nets_used | {""}
    bad = Counter()
    for t in B.tracks:
        n = sexpr.find(t, "net")
        if n is not None:
            name = _net_name(n, B.netmap)
            if name not in allowed:
                bad[name] += 1
    for name, cnt in sorted(bad.items(), key=lambda x: str(x[0])):
        diffs.append({"section": "tracks", "what": f"{cnt} track/via items on net not in input", "net": name})
    for key, z in B.zones_raw.items():
        diffs += _zone_fill_problems(key, z)

    _compare_project(inp, rtd, diffs)
    n = len(diffs)
    out = {"ok": n == 0, "diffs": diffs[:MAX_DIFFS], "n_diffs": n, "info": info}
    if pour:  # e11: only a board with an added zone carries the key (other results read as before)
        out["added_zones"] = pour
    return out


if __name__ == "__main__":  # python3 -m eval.integrity <input> <routed>
    import sys

    r = compare(sys.argv[1], sys.argv[2])
    print(json.dumps({"ok": r["ok"], "n_diffs": r["n_diffs"], "first": r["diffs"][:5], "info": r["info"]})[:2000])
