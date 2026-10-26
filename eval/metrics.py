"""Tier vector T0..T5 for one routed board (docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md §1.1). Method: README.md.

tiers(input_board, routed_board, runtime_s=None, reference=None) -> dict with
    T0_integrity_ok, T1_shorts, T2_legal_completion, T3_drc_errors, T4_constraint_violations (None until L5),
    T5_wl_ratio, T5_vias, T5_runtime_s, clean_pass, flags, detail.
Every DRC run uses the input's project rules (drc.run rules_from=input) plus the evaluator severity POLICY.
Fails closed: if anything cannot be evaluated, flags holds "error" and the tiers are None (= worst).

e9 (program.md Goal contract "Clean" and "Rule sets", approved 2026-10-14; task pcb-mrxc): a board with a rule set
(eval/rulesets.py, frozen in the rs form of its suite, eval/rs_cases.py) has its designer list beside the input
(input.designer.json). Its DRC runs with that rule set (the input's .kicad_pro and .kicad_dru are the rule set), e8's
per-net width and neck checks are off (the rule set's width rules replace them; the own width floor is MIN_TRACK_MM),
and an error-level violation is left out of T3 only when the designer list has one of the same type on the same item
uuids, none of its items is copper the board's router drew (track, arc, via, teardrop) and every footprint it names
(itself or through a pad) stands where it stood on the designer's board. T3_all keeps every error; the left-out ones
are in detail["left_out"]; legal completion prunes only copper named in a counted error. Joints without a teardrop are
counted in detail["teardrops"], never in T3. A board without a designer list is scored as under e8.
Before its DRC, a rule-set board's zones are refilled under its rule set on the scorer's working copy (eval/refill.py,
record in detail["zone_refill"]); the legal-completion rounds keep that fill minus the pruned copper and the stripped
fills (no second refill). The integrity check reads the files as written.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import subprocess
import tempfile
import uuid as uuidlib
from collections import Counter, defaultdict
from pathlib import Path

from eval import drc, geom, integrity, sexpr
from eval import widths  # noqa: E402,I001  (e8)
from eval import connectivity  # noqa: E402,I001  (e9, pcb-h325)
from eval import layout  # noqa: E402,I001  (e9, pcb-h325 step 2-ii)
from eval import structure  # noqa: E402,I001  (e11, pcb-nc4l: the structure score, shown, counts for nothing)
from eval import tidy  # noqa: E402,I001  (e12, pcb-932l: the tidiness numbers, shown; tidy_gain reads stored runs)
from eval import refill  # noqa: E402,I001  (e9, pcb-mrxc 2b-0a: zones refilled before DRC and connectivity)
from eval.sexpr import Q

EVALUATOR = "e13"
DESIGNER_SUFFIX = ".designer.json"  # e9: the designer list beside a rule-set board's input (eval/rulesets.py)
E9_DRU_MARK = "# e9 rule set"  # first comment of every e9 rule set's .kicad_dru (eval/rulesets.make)
LEFT_OUT_KEEP = 50  # left-out errors kept in a row's detail (all are counted)
# Types the evaluator always treats as errors, whatever the input project says. Floating copper
# (track_dangling, via_dangling) is illegal copper here; unconnected_items must never be ignored or the
# completion count would read 0.
FORCE_ERROR = ("shorting_items", "tracks_crossing", "clearance", "hole_clearance", "copper_edge_clearance",
               "track_width", "via_diameter", "annular_width", "drill_out_of_range",
               "microvia_drill_out_of_range", "hole_to_hole", "items_not_allowed", "item_on_disabled_layer",
               "zones_intersect", "unconnected_items", "track_dangling", "via_dangling")
POLICY = {t: "error" for t in FORCE_ERROR}
# Machine-dependent (footprint library tables), never counted.
ENV_TYPES = frozenset({"lib_footprint_issues", "lib_footprint_mismatch"})
COPY_THRESHOLD = 0.5  # share of the reference's copper items reproduced exactly
# kicad-cli 9.0.8 report caps (verified): at most 199 violations per type, 499 unconnected items.
VIOLATION_CAP = 199
UNCONNECTED_CAP = 499
# e9 (R10, comms/reviews/2026-10-15-review-c1-011624.md): the per-type limit is soft (threads overshoot: 200 seen for
# a 199 type) and clearance's is 499: a 1500-error probe reports 530 (runs/referee/pcb-mrxc/r10/probe_board.py).
# A type is capped when its reported count (all severities) reaches its limit.
TYPE_CAPS = {"clearance": 499, "unconnected_items": UNCONNECTED_CAP}


def type_cap(t: str) -> int:
    """kicad-cli 9.0.8's report limit for violation type t."""
    return TYPE_CAPS.get(t, VIOLATION_CAP)
PARTITION_LOAD = 300  # max sum(pads - 1) per net group when partitioning
MIN_TRACK_MM = 0.1  # e4: new tracks narrower than max(board min_track_width, this) are eval_track_width errors
MAX_PRUNE_ROUNDS = 200
# e8, letter 1 of comms/rfc/2026-10-13-track-width-rule.md: the width a new track must have.
#   "1A"  the board limit only: width_floor(input) = max(min_track_width of the input project, MIN_TRACK_MM)
#   "1B"  per net: the larger of that and the effective class width of the track's net in the INPUT project file
# Read in tiers() only. The suites' rule files are the same under both values (eval/widths.py).
WIDTH_LIMIT = "1B"
assert WIDTH_LIMIT in ("1A", "1B")
_NS = uuidlib.UUID("6f1d3c52-5e0a-4f61-9a43-2b7c1e0d9a10")
NET_KINDS = ("segment", "arc", "via", "zone", "pad")  # items that carry a net; any other copper is netless
_ACTUAL = re.compile(r"actual (-?[0-9]+(?:\.[0-9]+)?) mm")
_required_cache: dict[str, dict] = {}


def _sha(paths) -> str:
    h = hashlib.sha256()
    for p in paths:
        p = Path(p)
        h.update(p.name.encode())
        h.update(p.read_bytes() if p.is_file() else b"<none>")
    return h.hexdigest()


def _write(tree, path: Path) -> Path:
    path.write_text(sexpr.dump(tree) + "\n")
    return path


def _normalize_uuids(tree) -> int:
    """Give every copper item a unique uuid (deterministic), so DRC items can be traced back. Returns #fixed."""
    seen: set[str] = set()
    fixed = 0
    for i, c in enumerate(geom.copper(tree)):
        u = geom.uuid_of(c)
        if u is None or u in seen:
            new = str(uuidlib.uuid5(_NS, f"{i}:{sexpr.dump(c)}"))
            c[:] = [x for x in c if sexpr.head(x) not in ("uuid", "tstamp")] + [["uuid", Q(new)]]
            u = new
            fixed += 1
        seen.add(u)
    return fixed


def _detach_nets(tree, keep: set[str]) -> None:
    """In place: pads of nets outside `keep` lose their net; copper and zones of those nets are removed."""
    nm = geom.netmap(tree)
    for fp in sexpr.children(tree, "footprint"):
        for pad in sexpr.children(fp, "pad"):
            if geom.net_of(pad, nm) not in keep:
                pad[:] = [c for c in pad if sexpr.head(c) != "net"]
    tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.net_of(c, nm) not in keep)
               and not (sexpr.head(c) == "zone" and geom.net_of(c, nm) and geom.net_of(c, nm) not in keep)]


def unconnected(tree, inp: Path, td: Path, tag: str, force_partition: bool = False) -> dict:
    """Exact DRC unconnected count for `tree` under the input's rules, working around kicad-cli's report cap.

    kicad-cli 9.0.8 reports at most 499 unconnected items. If the cap is reached, the count is the sum over
    net groups (each group's pads keep their nets, all other nets are detached), every group below the cap.
    """
    r = drc.run(_write(tree, td / f"{tag}.kicad_pcb"), rules_from=inp, severity_overrides=POLICY)
    if r["unconnected"] < UNCONNECTED_CAP and not force_partition:
        return {"unconnected": r["unconnected"], "drc_runs": 1, "partitioned": False, "drc": r}
    size: dict[str, int] = {}
    for pad in geom.pads(tree):
        if pad.net:
            size[pad.net] = size.get(pad.net, 0) + 1
    groups, cur, load = [], set(), 0
    for net in sorted(size, key=lambda n: (-size[n], n)):
        if cur and load + size[net] - 1 > PARTITION_LOAD:
            groups.append(cur)
            cur, load = set(), 0
        cur.add(net)
        load += size[net] - 1
    if cur:
        groups.append(cur)
    total = 0
    for i, g in enumerate(groups):
        t = copy.deepcopy(tree)
        _detach_nets(t, g)
        rg = drc.run(_write(t, td / f"{tag}-part{i}.kicad_pcb"), rules_from=inp, severity_overrides=POLICY)
        if rg["unconnected"] >= UNCONNECTED_CAP:
            raise drc.DRCError(f"unconnected cap reached inside one net group ({sorted(g)[:3]}...)")
        total += rg["unconnected"]
    return {"unconnected": total, "drc_runs": 1 + len(groups), "partitioned": True, "drc": r}


def required_connections(input_board) -> dict:
    """DRC unconnected count on the input with all copper (tracks, vias, zone fills) removed. Cached by content."""
    inp = Path(input_board)
    key = _sha([inp, inp.with_suffix(".kicad_pro"), inp.with_suffix(".kicad_dru")])
    if key not in _required_cache:
        tree = sexpr.parse_file(inp)
        geom.strip_copper(tree)
        with tempfile.TemporaryDirectory(prefix="evalreq-") as td:
            u = unconnected(tree, inp, Path(td), "stripped")
        n, types = _error_count(u["drc"])
        _required_cache[key] = {"required": u["unconnected"], "required_partitioned": u["partitioned"],
                                "input_errors": n, "input_error_types": types}
    return dict(_required_cache[key])


def _error_count(r: dict) -> tuple[int, dict]:
    """Error-level violations minus ENV_TYPES, plus every excluded item (fail closed)."""
    n, types = 0, {}
    for t, sev in r["by_type"].items():
        if t in ENV_TYPES or t == "unconnected_items":
            continue
        k = sev.get("error", 0) + sev.get("excluded", 0)
        if k:
            types[t] = k
            n += k
    return n, types


def _bad_uuids(report: dict) -> set[str]:
    """uuids of every item named in an error-level (or excluded) violation, except ENV_TYPES."""
    out = set()
    for v in report.get("violations") or []:
        if v.get("type") in ENV_TYPES:
            continue
        if v.get("severity") in ("error", "exclusion") or v.get("excluded"):
            out |= {it["uuid"] for it in v.get("items") or [] if it.get("uuid")}
    return out


def _is_error(v: dict) -> bool:
    """An error-level or excluded violation outside ENV_TYPES: what _error_count counts and _bad_uuids names."""
    return v.get("type") not in ENV_TYPES and (v.get("severity") == "error" or drc._is_excluded(v))


def designer_of(input_board) -> dict | None:
    """e9: the designer list beside the input (<stem>.designer.json), None for a board without a rule set. A list
    without its keys, or an e9 rule set (.kicad_dru) without its list, raises: never scored without it."""
    inp = Path(input_board)
    p = inp.with_suffix(DESIGNER_SUFFIX)
    if p.is_file():
        d = json.loads(p.read_text())
        if not (isinstance(d, dict) and isinstance(d.get("errors"), list) and isinstance(d.get("owner"), dict)
                and isinstance(d.get("at"), dict)):
            raise ValueError(f"{p.name}: not a designer list (errors, owner, at)")
        return d
    dru = inp.with_suffix(".kicad_dru")
    if dru.is_file() and E9_DRU_MARK in dru.read_text(errors="replace"):
        raise ValueError(f"{inp.name}: an e9 rule set without its designer list ({p.name})")
    return None


def placement_of(tree) -> tuple[dict, dict]:
    """(item uuid -> footprint uuid for every footprint and its pads, footprint uuid -> sorted [[x, y, angle, layer]]
    of the footprints with that uuid). eval.rulesets.designer_list stores the same for the designer's board."""
    owner: dict[str, str] = {}
    at: dict[str, list] = defaultdict(list)
    for fp in sexpr.children(tree, "footprint"):
        u = geom.uuid_of(fp) or ""
        a = sexpr.find(fp, "at")
        lay = sexpr.find(fp, "layer")
        ang = float(a[3]) if len(a) > 3 and not isinstance(a[3], list) else 0.0
        at[u].append([round(float(a[1]), 4), round(float(a[2]), 4), round(ang % 360.0, 3),
                      str(lay[1]) if lay is not None and len(lay) > 1 else ""])
        owner[u] = u
        for p in sexpr.children(fp, "pad"):
            pu = geom.uuid_of(p)
            if pu:
                owner[pu] = u
    return owner, {k: sorted(v) for k, v in at.items()}


def _same_at(a, b) -> bool:
    if not a or not b or len(a) != len(b):
        return False
    for p, q in zip(sorted(a), sorted(b)):
        da = abs(float(p[2]) - float(q[2])) % 360.0
        if abs(p[0] - q[0]) > 1e-3 or abs(p[1] - q[1]) > 1e-3 or min(da, 360.0 - da) > 1e-2 or p[3] != q[3]:
            return False
    return True


def _is_teardrop(z) -> bool:
    a = sexpr.find(z, "attr")
    return a is not None and sexpr.find(a, "teardrop") is not None


def drawn_uuids(tree) -> set[str]:
    """uuids of copper a router draws: tracks, arcs, vias and teardrop zones. An error naming one always counts."""
    out = {geom.uuid_of(c) or "" for c in geom.copper(tree)}
    out |= {geom.uuid_of(z) or "" for z in sexpr.children(tree, "zone") if _is_teardrop(z)}
    return out - {""}


def split_errors(report: dict, designer: dict | None, tree) -> tuple[list, list]:
    """(counted, left_out) of the report's errors (_is_error). Without a designer list nothing is left out. With
    one, a violation is left out when the list holds one of the same type on the same sorted item uuids (each
    designer error leaves out at most one), no item is drawn copper (drawn_uuids) or lacks a uuid, and every item
    belongs to the same footprint as on the designer's board, standing where it stood there (or to none on both)."""
    errs = [v for v in report.get("violations") or [] if _is_error(v)]
    if designer is None:
        return errs, []
    want = Counter((e.get("type"), tuple(sorted(e.get("items") or []))) for e in designer["errors"])
    d_owner, d_at = designer["owner"], designer["at"]
    owner, at = placement_of(tree)
    drawn = drawn_uuids(tree)
    counted, left = [], []
    for v in errs:
        items = sorted(it.get("uuid") or "" for it in v.get("items") or [])
        key = (v.get("type"), tuple(items))
        ok = want[key] > 0 and bool(items) and all(u and u not in drawn for u in items)
        for u in items if ok else []:
            fu = owner.get(u)
            if fu != d_owner.get(u) or (fu is not None and not _same_at(at.get(fu), d_at.get(fu))):
                ok = False
                break
        if ok:
            want[key] -= 1
            left.append(v)
        else:
            counted.append(v)
    return counted, left


def _vkey(v: dict) -> tuple:
    """A violation's identity across reports: (type, sorted item uuids)."""
    return v.get("type"), tuple(sorted(it.get("uuid") or "" for it in v.get("items") or []))


def _keys(violations: list) -> Counter:
    return Counter(_vkey(v) for v in violations)


def _vsort(v: dict) -> tuple:
    from eval import rulesets  # late: rulesets reads this module's policy

    return rulesets.vsort(v)


def capped_types(r: dict) -> list:
    """Types of a drc.run report at KiCad's limit (type_cap; all severities), unconnected_items aside (counted by
    its own partition)."""
    return sorted(t for t, sev in r["by_type"].items()
                  if t != "unconnected_items" and sum(sev.values()) >= type_cap(t))


def cap_split(r: dict) -> tuple[list, list]:
    """(tile types, other types): the capped types of a drc.run report that hold an error or exclusion, split by
    whether tiles can complete them (eval.rulesets.TILE_TYPES). The others are connectivity types (dangling copper):
    pruning needs no completion for them (deleting copper never stops another item dangling, so repeated pruning ends
    at the same copper whatever subset each round reads), but a first report's count of them is a lower bound."""
    from eval import rulesets  # late: rulesets reads this module's policy

    err = [t for t in capped_types(r)
           if t not in ENV_TYPES and r["by_type"][t].get("error", 0) + r["by_type"][t].get("excluded", 0)]
    return [t for t in err if t in rulesets.TILE_TYPES], [t for t in err if t not in rulesets.TILE_TYPES]


def complete_report(r: dict, tree, inp, workdir, types) -> tuple[list, list, dict]:
    """R11: (every violation in a fixed order, the entries added, record). Each of `types` (tile types of report
    `r` at their limit, cap_split) is completed on tiles of `tree` (eval.rulesets.complete_types); the report's own
    entries all stay, and each key (type, sorted item uuids) gains the entries the tiles report beyond the report's
    count of it (R10: only adds). Raises RuntimeError or drc.DRCError (a tile stays at the limit, or KiCad fails)."""
    from eval import rulesets  # late: rulesets reads this module's policy

    first, capped = list(r["report"].get("violations") or []), list(types)
    comp = rulesets.complete_types(tree, inp, capped, workdir)
    have, added = _keys(first), []
    for v in comp["violations"]:
        k = _vkey(v)
        if have[k] > 0:
            have[k] -= 1
        else:
            added.append(v)
    rec = {"types": capped, "violations": len(comp["violations"]), "added": len(added), "record": comp["record"]}
    return sorted(first + added, key=rulesets.vsort), added, rec


def _types(violations: list) -> dict:
    out: dict[str, int] = {}
    for v in violations:
        out[v.get("type")] = out.get(v.get("type"), 0) + 1
    return out


def teardrops(tree) -> dict:
    """Joints (a track or arc end on a via or a pad of its own net, on the track's layer) and teardrop zones, per
    (net, layer); without_teardrop = the sum over (net, layer) of max(0, joints - teardrop zones). A count for the
    report (e9: joints without a teardrop are reported, not counted in T3), not a geometric match."""
    nm = geom.netmap(tree)
    vias = defaultdict(list)
    for c in sexpr.children(tree, "via"):
        at, size = sexpr.find(c, "at"), sexpr.find(c, "size")
        r = float(size[1]) / 2 if size is not None and len(size) > 1 else 0.0
        vias[geom.net_of(c, nm)].append((float(at[1]), float(at[2]), r, geom.layers_of(c)))
    pads = defaultdict(list)
    for p in geom.pads(tree, nm):
        if p.net:
            pads[p.net].append(p)
    joints: Counter = Counter()
    for c in geom.copper(tree):
        if sexpr.head(c) not in ("segment", "arc"):
            continue
        net, lay = geom.net_of(c, nm), (geom.layers_of(c) or [""])[0]
        for x, y in geom.end_points(c):
            on_via = any(math.hypot(x - vx, y - vy) <= vr + geom.EPS and (lays == ["*.Cu"] or lay in lays)
                         for vx, vy, vr, lays in vias.get(net, ()))
            if on_via or any(p.on_layer(lay) and p.contains(x, y) for p in pads.get(net, ())):
                joints[(net, lay)] += 1
    drops: Counter = Counter()
    for z in sexpr.children(tree, "zone"):
        if _is_teardrop(z):
            lay = sexpr.find(z, "layer")
            drops[(geom.net_of(z, nm), str(lay[1]) if lay is not None and len(lay) > 1 else "")] += 1
    return {"joints": sum(joints.values()), "teardrop_zones": sum(drops.values()),
            "without_teardrop": sum(max(0, n - drops[k]) for k, n in joints.items())}


def item_nets(tree) -> dict[str, str]:
    """uuid -> net name of every item in the board; "" for netless items (text, graphics, pads without net)."""
    nm = geom.netmap(tree)
    out: dict[str, str] = {}

    def walk(node):
        for c in node:
            if isinstance(c, list) and sexpr.head(c) not in ("uuid", "tstamp"):
                u = geom.uuid_of(c)
                if u is not None:
                    out.setdefault(u, geom.net_of(c, nm) if sexpr.head(c) in NET_KINDS else "")
                walk(c)
    walk(tree)
    return out


def count_shorts(report: dict, nets: dict[str, str]) -> tuple[int, dict]:
    """T1 from a DRC report: contacts between copper of two different nets.

    KiCad 9.0.8 reports a contact between a net and netless copper (copper text, a graphic, a pad without
    net) as `shorting_items` or as `clearance` with actual 0, depending on which item its (multi-threaded)
    clearance test visits first, so the same copper can get either type. T1 therefore never counts the type
    alone: a net-to-net contact counts 1; contacts with netless copper count only when one netless item
    touches k >= 2 nets (k - 1 shorts: a bridge). Every such contact is an error in T3 either way.
    Fails closed: a short-type violation naming an unknown uuid or not exactly two items counts 1, and a
    netless clearance violation whose distance cannot be read counts as a contact.
    """
    direct = 0
    touched: dict[str, set[str]] = defaultdict(set)
    for v in report.get("violations") or []:
        t = v.get("type")
        if (t not in drc.SHORT_TYPES and t != "clearance") or drc._is_excluded(v):
            continue
        items = v.get("items") or []
        ns = [nets.get(it.get("uuid") or "") for it in items]
        if t == "clearance":
            m = _ACTUAL.search(v.get("description") or "")
            if (m is not None and float(m.group(1)) > 0) or len(items) != 2 or None in ns:
                continue
        elif len(items) != 2 or None in ns:
            direct += 1
            continue
        a, b = ns
        if a and b:
            direct += a != b
        elif a or b:
            touched[items[0 if not a else 1]["uuid"]].add(a or b)
    bridges = sum(len(s) - 1 for s in touched.values())
    return direct + bridges, {"net_contacts": direct, "netless_contacts": sum(len(s) for s in touched.values()),
                              "netless_bridges": bridges}


def _track_key(c) -> tuple:
    """Identity of a track segment or arc for 'is it in the input board': kind, layer, end points, width."""
    lay = sexpr.find(c, "layer")
    w = sexpr.find(c, "width")
    pts = tuple(sorted((round(x, 4), round(y, 4)) for x, y in geom.copper_points(c)))
    return (sexpr.head(c), str(lay[1]) if lay is not None else "", pts,
            round(float(w[1]), 6) if w is not None and len(w) > 1 else None)


def track_keys(tree) -> frozenset:
    return frozenset(_track_key(c) for c in geom.copper(tree) if sexpr.head(c) in ("segment", "arc"))


def width_floor(input_board) -> float:
    """max(board minimum track width of the input's .kicad_pro, MIN_TRACK_MM); MIN_TRACK_MM if unreadable."""
    try:
        pro = json.loads(Path(input_board).with_suffix(".kicad_pro").read_text())
        board_min = float(pro["board"]["design_settings"]["rules"].get("min_track_width") or 0.0)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        board_min = 0.0
    return max(board_min, MIN_TRACK_MM)


def own_checks(tree, floor: float | None = None, input_tracks: frozenset = frozenset(), net_floor=None,
               neck_exempt=None) -> list[dict]:
    """Evaluator checks KiCad DRC does not make: copper outside the outline box, track ends on another net's pad,
    and (when `floor` is given) new tracks narrower than `floor` mm (tracks whose key is in `input_tracks` came
    with the input board and are never flagged). Blind/buried/micro vias count on the layers they span.
    e8: with `net_floor` (net -> mm or None) a track's limit is the larger of `floor` and its net's value; with
    `neck_exempt` (a set of net names; None = check off) every new track of a neck (eval.widths.necks) on a net
    outside that set is an eval_track_neck error, unless it is already named for its width."""
    nm = geom.netmap(tree)
    out = []
    box = geom.outline_box(tree)
    pads = [p for p in geom.pads(tree, nm) if p.net]
    for c in geom.copper(tree):
        u = geom.uuid_of(c)
        if box is not None:
            for x, y in geom.copper_points(c):
                if not (box[0] - geom.EPS <= x <= box[2] + geom.EPS and box[1] - geom.EPS <= y <= box[3] + geom.EPS):
                    out.append({"type": "eval_copper_outside_board", "uuid": u, "at": [x, y]})
                    break
        net = geom.net_of(c, nm)
        lays = geom.layers_of(c)
        for x, y in geom.end_points(c):
            hit = next((p for p in pads if p.net != net and p.contains(x, y)
                        and any(lay == "*.Cu" or p.on_layer(lay) for lay in lays)), None)
            if hit is not None:
                out.append({"type": "eval_net_mismatch", "uuid": u, "at": [x, y], "net": net,
                            "pad": f"{hit.ref}.{hit.number}", "pad_net": hit.net})
                break
    # tracks/vias sharing an end point (same layer, or through a via spanning that layer) must carry the same net.
    # A track is ("T", {layer}); a through via ("*", None); a blind/buried/micro via ("V", {layers it spans}).
    ends: dict[tuple, list] = defaultdict(list)
    for c in geom.copper(tree):
        if sexpr.head(c) == "via":
            span = geom.via_span(c)
            kind, lays = ("*", None) if span is None else ("V", set(span))
        else:
            kind, lays = "T", set(geom.layers_of(c)[:1])
        for x, y in geom.end_points(c):
            ends[(round(x, 4), round(y, 4))].append((kind, lays, geom.net_of(c, nm), geom.uuid_of(c)))
    flagged = {o["uuid"] for o in out}
    for (x, y), items in ends.items():
        track_layers = {lay for i in items if i[0] == "T" for lay in i[1]}
        for lay in sorted(track_layers) or ["*"]:
            grp = [i for i in items if lay == "*" or i[0] == "*" or lay in i[1]]
            if len({i[2] for i in grp}) > 1:
                for _, _, net, u in grp:
                    if u not in flagged:
                        flagged.add(u)
                        out.append({"type": "eval_net_mismatch", "uuid": u, "at": [x, y], "net": net,
                                    "what": "shares an end point with copper of another net"})
    if floor is not None:
        for c in geom.copper(tree):
            if sexpr.head(c) not in ("segment", "arc") or _track_key(c) in input_tracks:
                continue
            w = sexpr.find(c, "width")
            try:
                width = float(w[1]) if w is not None and len(w) > 1 else 0.0
            except ValueError:
                width = 0.0
            limit = floor
            if net_floor is not None:
                limit = max(floor, net_floor(geom.net_of(c, nm)) or 0.0)
            if width < limit - geom.EPS:
                pts = geom.copper_points(c)
                out.append({"type": "eval_track_width", "uuid": geom.uuid_of(c), "at": list(pts[0]) if pts else None,
                            "width": width, "min": limit})
    if neck_exempt is not None:
        b = widths.board_of(tree)  # the reader the rule files were generated with
        given = {geom.uuid_of(c) for c in geom.copper(tree)
                 if sexpr.head(c) in ("segment", "arc") and _track_key(c) in input_tracks}
        thin = {o["uuid"] for o in out if o["type"] == "eval_track_width"}
        for net, groups in sorted(widths.necks(b.pieces, b.via_at).items()):
            if net in neck_exempt:
                continue
            for i in sorted({i for g in groups for i in g}):
                p = b.pieces[i]
                if p.uuid not in given and p.uuid not in thin:
                    out.append({"type": "eval_track_neck", "uuid": p.uuid, "at": list(p.ends[0]) if p.ends else None,
                                "net": net, "width": p.width})
    return out


def _fingerprint(tree) -> set:
    fp = set()
    for c in geom.copper(tree):
        lay = geom.layers_of(c)[0] if sexpr.head(c) != "via" else "via"
        pts = sorted((round(x, 3), round(y, 3)) for x, y in geom.copper_points(c))
        w = sexpr.find(c, "width") or sexpr.find(c, "size")
        fp.add((sexpr.head(c), lay, tuple(pts), round(float(w[1]), 3) if w is not None else None))
    return fp


def copy_similarity(routed_tree, reference_board) -> float:
    ref = _fingerprint(sexpr.parse_file(reference_board))
    if not ref:
        return 0.0
    return len(ref & _fingerprint(routed_tree)) / len(ref)


def _hpwl(tree) -> float:
    by_net = defaultdict(list)
    for p in geom.pads(tree):
        if p.net:
            by_net[p.net].append((p.x, p.y))
    tot = 0.0
    for pts in by_net.values():
        if len(pts) >= 2:
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            tot += (max(xs) - min(xs)) + (max(ys) - min(ys))
    return tot


def tiers(input_board, routed_board, runtime_s=None, reference=None) -> dict:
    inp, rtd = Path(input_board), Path(routed_board)
    res: dict = {"evaluator": EVALUATOR, "input": str(inp), "routed": str(rtd),
                 "T0_integrity_ok": None, "T1_shorts": None, "T2_legal_completion": None, "T3_drc_errors": None,
                 "T3_all": None, "T4_constraint_violations": None, "T5_wl_ratio": None, "T5_vias": None,
                 "T5_runtime_s": runtime_s, "clean_pass": False, "flags": [], "detail": {}}
    det = res["detail"]
    integ = integrity.compare(inp, rtd)
    res["T0_integrity_ok"] = integ["ok"]
    det["integrity"] = {"n_diffs": integ["n_diffs"], "first_diffs": integ["diffs"][:5]}
    pours_ok = {r["uuid"] for r in integ.get("added_zones", []) if r["ok"]}
    if integ.get("added_zones"):  # e11 pour rule (eval/pours.py): only a board with an added zone has the key
        det["added_zones"] = [{k: r[k] for k in ("uuid", "net", "layers", "ok", "why")} for r in integ["added_zones"]]
    try:
        tree = sexpr.parse_file(rtd)
        det["uuids_assigned"] = _normalize_uuids(tree)
        designer = designer_of(inp)
        req = required_connections(inp)
        req_list = connectivity.required_of(inp)  # e9: the designer's required joins; None without a list
        if designer is not None and req_list is None:
            raise ValueError(f"{inp.name}: a rule-set board without its required list ({connectivity.REQUIRED_SUFFIX})")
        det.update(req)
        with tempfile.TemporaryDirectory(prefix="evalmet-") as tds:
            td = Path(tds)
            fill = None
            if designer is not None:  # e9 (R2): zones refilled under the rule set before DRC and connectivity
                fill = det["zone_refill"] = refill.refill_tree(tree, inp, td)
            elif pours_ok:  # e11: a board without a rule set gets KiCad's fill of its added zones only
                fill = det["zone_refill"] = refill.refill_tree(tree, inp, td, only=pours_ok)
            fresh = det["uuids_assigned"] == 0 and not (fill and fill["zones"])
            work = rtd if fresh else _write(tree, td / "routed.kicad_pcb")
            r = drc.run(work, rules_from=inp, severity_overrides=POLICY, return_report=True)
            if fill is not None:
                refill.check_version(fill, r["kicad_version"])
            old_tracks = track_keys(sexpr.parse_file(inp))
            if designer is None:  # e8's limits, from the input's project file
                floor = width_floor(inp)
                net_floor = widths.net_floor(inp) if WIDTH_LIMIT == "1B" else None
                exempt = widths.neck_exempt(inp)
                det["track_width_limit"] = "1B" if net_floor is not None else "1A"
            else:  # e9: the rule set's width rules are in its .kicad_dru; the own floor only catches 0 mm tracks
                floor, net_floor, exempt = MIN_TRACK_MM, None, None
                det["track_width_limit"] = "rule set"
            det["track_width_floor_mm"] = floor
            det["neck_check"] = exempt is not None
            own = own_checks(tree, floor, old_tracks, net_floor, exempt)
            n_err, err_types = _error_count(r)
            for o in own:
                err_types[o["type"]] = err_types.get(o["type"], 0) + 1
            counted, left = split_errors(r["report"], designer, tree)
            res["T1_shorts"], short_detail = count_shorts(r["report"], item_nets(tree))
            det["shorts"] = short_detail | {"kicad_short_violations": r["shorts"]}
            res["T3_all"] = n_err + len(own)
            capped = capped_types(r)
            # R11 (comms/reviews/2026-10-15-review-c1-014951.md): a type at KiCad's limit (counted or excused) is
            # completed on tiles (complete_report); R10's rule holds: the rerun only adds, and the first report's
            # split stays inside the full one (per key, counted and left-out only grow), else the row reads clean
            # unknown (detail.cap_unknown), never clean, its T3 a lower bound. A capped connectivity type can't be
            # tiled: R11 (5)(b) for it: detail.cap_counted, flag "cap", T3 a lower bound, never clean.
            tile_t, other_t = cap_split(r)
            if other_t:
                det["cap_counted"] = other_t
            if tile_t:
                try:
                    full, added, crec = complete_report(r, tree, inp, td / "cap0", tile_t)
                    c_all, l_all = split_errors({"violations": full}, designer, tree)
                    if not (_keys(counted) <= _keys(c_all) and _keys(left) <= _keys(l_all)):
                        raise RuntimeError("cap rerun changed the first report's split")
                    add_err = [v for v in added if _is_error(v)]
                    for v in add_err:
                        err_types[v.get("type")] = err_types.get(v.get("type"), 0) + 1
                    res["T3_all"] += len(add_err)
                    det["cap_rerun"] = {"first": crec | {"counted": len(c_all) - len(counted),
                                                         "left_out": len(l_all) - len(left)}, "rounds": []}
                    counted, left = c_all, l_all
                except (RuntimeError, drc.DRCError) as e:
                    det["cap_unknown"] = tile_t
                    det["cap_rerun"] = {"first": {"types": tile_t, "error": f"{type(e).__name__}: {e}"[:300]},
                                        "rounds": []}
            counted = sorted(counted, key=_vsort)  # R11 (2): pruning reads a fixed order
            res["T3_drc_errors"] = res["T3_all"] - len(left)
            det.update({"kicad_version": r["kicad_version"], "error_types": err_types, "own_checks": own[:20],
                        "capped_types": capped, "unconnected_raw": r["unconnected"],
                        "drc_runtime_s": r["runtime_s"], "ignored_rules": r["ignored_rules"],
                        "excluded": r["excluded"], "rule_set": designer is not None})
            if designer is not None:
                lt = _types(left)
                det["counted_types"] = {t: n - lt.get(t, 0) for t, n in err_types.items() if n - lt.get(t, 0)}
                det["left_out"] = {"n": len(left), "types": lt,
                                   "first": [{"type": v.get("type"),
                                              "items": sorted(it.get("uuid") or "" for it in v.get("items") or [])}
                                             for v in left[:LEFT_OUT_KEEP]]}
                det["designer_capped"] = sorted(set(designer.get("capped_types") or []) & set(err_types))
                det["teardrops"] = teardrops(tree)
            # legal completion: delete copper named in any counted error and strip fills of zones named in one,
            # repeated until no copper is named (the 199-per-type cap can hide items in the first report)
            legal = copy.deepcopy(tree)
            bad = _bad_uuids({"violations": counted}) | {o["uuid"] for o in own if o["uuid"]}
            deleted, stripped, rounds = 0, 0, 0
            while True:
                cu = {geom.uuid_of(c) for c in geom.copper(legal)}
                zones = {geom.uuid_of(z) for z in sexpr.children(legal, "zone")
                         if any(sexpr.head(c) in geom.FILL_KINDS for c in z)}
                bad_cu, bad_zones = bad & cu, bad & zones
                if not bad_cu and not bad_zones:
                    break
                rounds += 1
                if rounds > MAX_PRUNE_ROUNDS:
                    raise drc.DRCError("legal-completion pruning did not converge")
                legal[:] = [c for c in legal
                            if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad_cu)]
                for z in sexpr.children(legal, "zone"):
                    if geom.uuid_of(z) in bad_zones:
                        z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS]
                deleted, stripped = deleted + len(bad_cu), stripped + len(bad_zones)
                rr = drc.run(_write(legal, td / f"legal{rounds}.kicad_pcb"), rules_from=inp,
                             severity_overrides=POLICY, return_report=True)
                again = own_checks(legal, floor, old_tracks, net_floor, exempt)
                rv, rcap = rr["report"].get("violations") or [], cap_split(rr)[0]
                if rcap:  # R11 (1): every prune round whose report is capped again is completed too
                    rounds_rec = det.setdefault("cap_rerun", {"first": None, "rounds": []})["rounds"]
                    try:
                        rv, _radd, rrec = complete_report(rr, legal, inp, td / f"cap{rounds}", rcap)
                        rounds_rec.append({"round": rounds} | rrec)
                    except (RuntimeError, drc.DRCError) as e:
                        det["cap_unknown"] = sorted(set(det.get("cap_unknown") or []) | set(rcap))
                        rounds_rec.append({"round": rounds, "types": rcap, "error": f"{type(e).__name__}: {e}"[:300]})
                rc_counted = sorted(split_errors({"violations": rv}, designer, legal)[0], key=_vsort)
                bad = _bad_uuids({"violations": rc_counted}) | {o["uuid"] for o in again if o["uuid"]}
            det.update({"deleted_copper": deleted, "stripped_zone_fills": stripped, "prune_rounds": rounds})
            if rounds == 0 and r["unconnected"] < UNCONNECTED_CAP:
                after = r["unconnected"]
            else:
                u = unconnected(legal, inp, td, "legal-final")
                after = u["unconnected"]
                det["unconnected_partitioned"] = u["partitioned"]
            det["unconnected_legal"] = after
            if req_list is not None:  # e9: T2 over the designer's required joins (eval/connectivity.py)
                legal_p = work if rounds == 0 else td / f"legal{rounds}.kicad_pcb"
                rc = connectivity.clusters(legal_p)
                sc = connectivity.score(req_list, rc)
                det["required_joins"] = {"made": sc["made"], "suite_nets": sc["required_suite_nets"],
                                         "all": sc["required_all"], "designer_open": sc["designer_open"],
                                         "pads_not_found": sc["pads_not_found"], "kicad_check": rc["ok"]}
                if not rc["ok"]:
                    res["flags"].append("conn_check")
            lay = layout.layout_of(inp)  # e9 (pcb-h325 2-ii): the four layout numbers on the legal copper
            if lay is not None:
                det["layout"] = {"version": layout.numbers(legal, lay["c_mm"], lay["required"]),
                                 "designer": lay["designer"]}
            sb = structure.row_block(inp, legal, det.get("layout"))  # e11: shown; no tier, flag or rule reads it
            if sb is not None:
                det["structure"] = sb
            tb = tidy.row_block(inp, legal)  # e12: shown; no tier, flag or rule of tiers() reads it
            if tb is not None:
                det["tidy"] = tb
        if req_list is not None:
            res["T2_legal_completion"] = sc["T2"]
        else:
            need = req["required"]
            res["T2_legal_completion"] = (1.0 if after == 0 else 0.0) if need == 0 else max(0.0, 1.0 - after / need)
        wl = sum(geom.length(c) for c in geom.copper(tree))
        hp = _hpwl(tree)
        res["T5_wl_ratio"] = round(wl / hp, 6) if hp > 0 else None
        res["T5_vias"] = len(sexpr.children(tree, "via"))
        det["wirelength_mm"], det["hpwl_mm"] = round(wl, 4), round(hp, 4)
        if reference is not None:
            det["copy_similarity"] = round(copy_similarity(tree, reference), 4)
    except (drc.DRCError, connectivity.ConnError, subprocess.TimeoutExpired, OSError, ValueError, KeyError, IndexError,
            TypeError) as e:
        res["flags"].append("error")
        det["error"] = f"{type(e).__name__}: {e}"[:500]
        for k in ("T1_shorts", "T2_legal_completion", "T3_drc_errors", "T3_all", "T5_wl_ratio", "T5_vias"):
            res[k] = None
    if not res["T0_integrity_ok"]:
        res["flags"].append("T0")
    if res["T1_shorts"]:
        res["flags"].append("T1")
    if res["T2_legal_completion"] is not None and res["T2_legal_completion"] < 1.0:
        res["flags"].append("T2")
    if res["T3_drc_errors"]:
        res["flags"].append("T3")
    if det.get("copy_similarity", 0.0) >= COPY_THRESHOLD:
        res["flags"].append("copy")
    if det.get("cap_unknown") or det.get("cap_counted"):
        res["flags"].append("cap")
    res["clean_pass"] = (res["T0_integrity_ok"] is True and res["T1_shorts"] == 0
                         and res["T2_legal_completion"] == 1.0 and res["T3_drc_errors"] == 0
                         and not det.get("cap_unknown") and not det.get("cap_counted"))
    return res


if __name__ == "__main__":  # python3 -m eval.metrics <input> <routed> [runtime_s] [reference]
    import sys

    a = sys.argv[1:]
    out = tiers(a[0], a[1], float(a[2]) if len(a) > 2 and a[2] != "-" else None, a[3] if len(a) > 3 else None)
    print(json.dumps({k: v for k, v in out.items() if k != "detail"} |
                     {"detail": {k: out["detail"].get(k) for k in ("required", "unconnected_legal", "error_types",
                                                                     "deleted_copper", "error")}}))
