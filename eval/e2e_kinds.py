"""Per-board breakdowns for the end-to-end row (eval.e2e). e6 draft, informational. None of them changes P0_ok or
a tier: they say what a T1 or T3 count is made of, and what the placed board already holds before any routing.

  pad_conflicts  from the KiCad DRC report P0 takes of the placed, unrouted board: violations of type
                 shorting_items, clearance or hole_clearance whose two items are pads of two different footprints,
                 at least one of them free. (Courtyards are compared per side, so a through-hole part on one side
                 under a surface part on the other passes P0 with such conflicts: docs/decisions/ADR-0007 am. 2.)
  t1_kinds       the contacts T1 counts on the routed board (eval.metrics.count_shorts on subsets of the report):
                 pad_to_pad (two pads of two footprints, no track, via or zone in the item pair),
                 with_track_via_zone (at least one item is a track, a via or a zone), other, and netless_bridges.
  t3_kinds       T3's errors by type (the tier's own error_types), and courtyards_overlap split into
                 fixed_fixed (no placement can clear them) and with_free.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from . import drc, geom, metrics, sexpr

PAD_CONFLICT_TYPES = ("shorting_items", "clearance", "hole_clearance")
ROUTER_KINDS = ("track", "via", "zone")
_TOP = {"segment": "track", "arc": "track", "via": "via", "zone": "zone"}


def board_items(tree) -> dict:
    """{"refs": {footprint uuid: reference}, "kinds": {uuid: (kind, footprint uuid or None)}} of a parsed board;
    kind is pad, track (segment or arc), via, zone or footprint."""
    refs: dict[str, str] = {}
    kinds: dict[str, tuple[str, str | None]] = {}
    for c in tree:
        if not isinstance(c, list):
            continue
        h, u = sexpr.head(c), geom.uuid_of(c)
        if h == "footprint":
            if u is None:
                continue
            refs[u] = geom.ref_of(c)
            kinds[u] = ("footprint", u)
            for k in c:
                if isinstance(k, list) and sexpr.head(k) in ("pad", "zone"):
                    ku = geom.uuid_of(k)
                    if ku is not None:
                        kinds[ku] = (str(sexpr.head(k)), u)
        elif h in _TOP and u is not None:
            kinds[u] = (_TOP[h], None)
    return {"refs": refs, "kinds": kinds}


def free_of(items: dict, fixed_uuids: set[str]) -> set[str]:
    return {u for u in items["refs"] if u not in fixed_uuids}


def _pair(v: dict, kinds: dict) -> list:
    return [kinds.get(str(i.get("uuid"))) for i in v.get("items") or []]


def pad_conflicts(report: dict, items: dict, free: set[str]) -> dict:
    """{"n", "by_type", "n_pairs", "pairs" (first 20, by reference), "capped_types"} from the placed board's DRC."""
    kinds, refs = items["kinds"], items["refs"]
    by_type: Counter = Counter()
    seen: Counter = Counter()
    pairs: set[tuple[str, str]] = set()
    for v in report.get("violations") or []:
        t = v.get("type")
        if t not in PAD_CONFLICT_TYPES:
            continue
        seen[t] += 1
        ks = _pair(v, kinds)
        if len(ks) != 2 or any(k is None or k[0] != "pad" for k in ks):
            continue
        fa, fb = ks[0][1], ks[1][1]
        if fa == fb or not (fa in free or fb in free):
            continue
        by_type[t] += 1
        pairs.add(tuple(sorted((refs.get(fa, "?"), refs.get(fb, "?")))))
    return {"n": sum(by_type.values()), "by_type": dict(sorted(by_type.items())), "n_pairs": len(pairs),
            "pairs": ["/".join(p) for p in sorted(pairs)[:20]],
            "capped_types": sorted(t for t, n in seen.items() if n >= metrics.VIOLATION_CAP)}


def short_kind(v: dict, kinds: dict) -> str:
    ks = _pair(v, kinds)
    if any(k is not None and k[0] in ROUTER_KINDS for k in ks):
        return "with_track_via_zone"
    if len(ks) == 2 and all(k is not None and k[0] == "pad" for k in ks) and ks[0][1] != ks[1][1]:
        return "pad_to_pad"
    return "other"


def t1_kinds(report: dict, nets: dict[str, str], items: dict) -> dict:
    """T1's contacts by kind. Each kind is metrics.count_shorts on the violations of that kind, so the counting
    rule is the tier's own; bridges through netless copper are not split. total = the count over the whole report."""
    groups: dict[str, list] = {"pad_to_pad": [], "with_track_via_zone": [], "other": []}
    for v in report.get("violations") or []:
        groups[short_kind(v, items["kinds"])].append(v)
    total, det = metrics.count_shorts(report, nets)
    out = {k: metrics.count_shorts({"violations": vs}, nets)[1]["net_contacts"] for k, vs in groups.items()}
    out["netless_bridges"] = det["netless_bridges"]
    out["total"] = total
    return out


def t3_kinds(error_types: dict, report: dict, free: set[str]) -> dict:
    """{"by_type": the tier's error_types, "courtyards_overlap": {"fixed_fixed", "with_free"}}; the split counts
    the items T3 counts (error level or excluded) in the routed board's DRC report."""
    ff = wf = 0
    for v in report.get("violations") or []:
        if v.get("type") != "courtyards_overlap" or not (v.get("severity") == "error" or drc._is_excluded(v)):
            continue
        if any(str(i.get("uuid")) in free for i in v.get("items") or []):
            wf += 1
        else:
            ff += 1
    return {"by_type": dict(sorted((error_types or {}).items())),
            "courtyards_overlap": {"fixed_fixed": ff, "with_free": wf}}


def parse(board) -> dict:
    """board_items plus the item nets of a board file (one parse)."""
    tree = sexpr.parse_file(Path(board))
    return {**board_items(tree), "nets": metrics.item_nets(tree)}
