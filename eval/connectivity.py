"""Required connections of evaluator e9 (program.md Goal contract, approved 2026-10-15; task pcb-h325): which pads a
board joins with copper, by KiCad 9.0.8's own connectivity, and T2 over the designer's joins.

The designer's list (input.required.json, frozen beside each rule-set board by `python -m eval.rulesets freeze`) holds
the groups of pads the designer's routed board (runs/fixtures/<fixture>/raw.kicad_pcb) joins with tracks, vias and
filled zones, keyed by the suite board's own pads and kept to pads on the suite's own nets (a pad the suite input
leaves netless, or on another net, is never asked of a router). A pad pair the designer left open is in no group and
counts neither way.

    clusters(board, fill_unfilled=False)  pcbnew in a subprocess of the system Python (as eval/kicad_py.py):
        {"pads": [{"key", "ref", "num", "net"}], "nets": {net: [[pad index...] per group]}, "check": {...}}
    designer_list(raw, suite_board)       the frozen list (raw board's groups on the suite board's pad keys)
    score(req, routed)                    {"T2", "made", "required"...}: per designer group G, |G| minus the number of
                                          the routed board's groups among G's pads; T2 = made / required

Connectivity: BOARD.BuildConnectivity(); each pad's, track's and via's direct neighbours (GetConnectedPads,
GetConnectedTracks) joined into groups. A zone is one node per (layer, filled island). An item KiCad lists as
connected to the zone joins an island on a layer the item is on by KiCad's own test (CN_VISITOR::
checkZoneItemConnection): an anchor (track ends, via or pad centre) inside the island, else, for a pad or a via, its
flashed shape colliding with the island. Fills are the board's stored fills (a routed board's own fills; for the
designer's board, a zone with no stored fill at all is filled first). Check on every board: the groups of every net
(with or without pads, islands touching nothing left out) minus one, summed, equal KiCad's GetUnconnectedCount.

Pad key: footprint uuid | reference | pad number | position in the footprint frame (um, rotation removed), so a part
the placer moves or turns keeps its keys. Units: mm in the outputs; nm only inside pcbnew.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from eval.kicad_py import KICAD_PYTHON, KICAD_VERSION

REQUIRED_SUFFIX = ".required.json"
TOL_UM = 5  # frame positions within this many um are the same pad (rotation rounding)
TIMEOUT_S = 900.0


class ConnError(RuntimeError):
    pass


_SCRIPT = r'''
import json, sys
import pcbnew
want, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
fill_unfilled = "--fill-unfilled" in sys.argv
if pcbnew.Version().split("+")[0] != want:
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()})); sys.exit(2)


def pad_key(p):
    fp = p.GetParentFootprint()
    r = p.GetFPRelativePosition()
    return "%s|%s|%s|%d,%d" % (fp.m_Uuid.AsString(), fp.GetReference(), p.GetNumber(), round(r.x / 1000),
                               round(r.y / 1000))


class UF:
    def __init__(self):
        self.p = {}

    def find(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, c):
        ra, rc = self.find(a), self.find(c)
        if ra != rc:
            self.p[ra] = rc


def iid(it):
    # uuid alone is not unique on boards from old KiCad files (items of different nets share one): add the net,
    # the kind and the position, so only identical copies on one net (connected anyway) share a node
    p = it.GetPosition()
    return "%s|%d|%d|%d,%d" % (it.m_Uuid.AsString(), it.GetNetCode(), it.Type(), p.x, p.y)


def copper_zones(b):
    return [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetCode() > 0 and z.IsOnCopperLayer()]


def anchors(it):
    if it.Type() in (pcbnew.PCB_TRACE_T, pcbnew.PCB_ARC_T):
        return [it.GetStart(), it.GetEnd()]
    return [it.GetPosition()]


def touches(it, poly, island, i, layer):
    """KiCad's zone-item test: an anchor inside island i, else (pads, vias) the flashed shape collides with it."""
    if any(poly.Contains(a, i) for a in anchors(it)):
        return True
    if it.Type() in (pcbnew.PCB_PAD_T, pcbnew.PCB_VIA_T):
        return bool(island.Collide(it.GetEffectiveShape(layer, pcbnew.FLASHING_ALWAYS_FLASHED)))
    return False


b = pcbnew.LoadBoard(src)
zs = copper_zones(b)
unfilled = [z for z in zs if not any(z.HasFilledPolysForLayer(l) and z.GetFilledPolysList(l).OutlineCount()
                                     for l in z.GetLayerSet().CuStack())]
if fill_unfilled and unfilled:
    v = pcbnew.ZONES()
    for z in unfilled:
        v.append(z)
    pcbnew.ZONE_FILLER(b).Fill(v)
b.BuildConnectivity()
conn = b.GetConnectivity()
uf = UF()
pads = list(b.GetPads())
pidx = {iid(p): i for i, p in enumerate(pads)}
net_of = {}
for it in [p for p in pads if p.GetNetCode() > 0] + [t for t in b.GetTracks() if t.GetNetCode() > 0]:
    a = iid(it)
    uf.find(a)
    net_of[a] = it.GetNetname()
    for q in list(conn.GetConnectedPads(it)) + list(conn.GetConnectedTracks(it)):
        if q.GetNetCode() == it.GetNetCode():
            uf.union(a, iid(q))
unassigned = 0
for z in zs:
    cands = [q for q in list(conn.GetConnectedPads(z)) + list(conn.GetConnectedTracks(z))
             if q.GetNetCode() == z.GetNetCode()]
    hit_any = set()
    for l in z.GetLayerSet().CuStack():
        if not z.HasFilledPolysForLayer(l):
            continue
        poly = z.GetFilledPolysList(l)
        n = poly.OutlineCount()
        islands = [poly.UnitSet(i) for i in range(n)]
        for i in range(n):
            node = "%s@%d#%d" % (iid(z), l, i)
            uf.find(node)
            net_of[node] = z.GetNetname()
        for q in cands:
            if not q.IsOnLayer(l):
                continue
            for i in range(n):
                if touches(q, poly, islands[i], i, l):
                    uf.union(iid(q), "%s@%d#%d" % (iid(z), l, i))
                    hit_any.add(iid(q))
    unassigned += sum(1 for q in cands if iid(q) not in hit_any)
groups = {}
for a in list(uf.p):
    groups.setdefault(uf.find(a), []).append(a)
nets, per_net, padless, zone_only = {}, {}, 0, 0
for members in groups.values():
    net = net_of[members[0]]
    ps = sorted(pidx[m] for m in members if m in pidx)
    if ps:
        nets.setdefault(net, []).append(ps)
    elif all("@" in m for m in members):
        zone_only += 1  # an island touching nothing: KiCad's ratsnest leaves it out
        continue
    else:
        padless += 1
    per_net[net] = per_net.get(net, 0) + 1
mine = sum(k - 1 for k in per_net.values())
nets = {k: sorted(v) for k, v in nets.items()}
kicad = int(conn.GetUnconnectedCount(False))
out = {"ok": kicad == mine, "kicad": pcbnew.Version(),
       "pads": [{"key": pad_key(p), "ref": p.GetParentFootprint().GetReference(), "num": p.GetNumber(),
                 "net": p.GetNetname()} for p in pads],
       "nets": nets,
       "check": {"kicad_unconnected": kicad, "groups_minus_one": mine, "padless_groups": padless,
                 "zone_only_islands": zone_only, "zone_items_unassigned": unassigned,
                 "zones": len(zs), "zones_no_stored_fill": len(unfilled), "filled": bool(fill_unfilled and unfilled)}}
json.dump(out, open(dst, "w"))
print(json.dumps({"ok": out["ok"], **out["check"]}))
'''


def clusters(board, fill_unfilled: bool = False, timeout: float = TIMEOUT_S) -> dict:
    """The board's pads and, per net, its groups of joined pads (KiCad 9.0.8 connectivity, stored fills)."""
    with tempfile.TemporaryDirectory(prefix="evalconn-") as td:
        out = Path(td) / "conn.json"
        cmd = [KICAD_PYTHON, "-c", _SCRIPT, KICAD_VERSION, str(board), str(out)]
        r = subprocess.run(cmd + (["--fill-unfilled"] if fill_unfilled else []), capture_output=True, text=True,
                           timeout=timeout)
        if r.returncode != 0 or not out.is_file():
            raise ConnError(f"connectivity failed on {Path(board).name}: {(r.stdout + r.stderr).strip()[-300:]}")
        return json.loads(out.read_text())


def _split(key: str) -> tuple[str, str, str, int, int]:
    fu, rest = key.split("|", 1)
    ref, num, xy = rest.rsplit("|", 2)
    x, y = map(int, xy.split(","))
    return fu, ref, num, x, y


def matcher(keys):
    """A function key -> one of `keys`: the same key, else the same footprint uuid (or else the same reference), pad
    number and frame position within TOL_UM; None if no such key or more than one."""
    ks = set(keys)
    by_num = {}
    for k in ks:
        fu, ref, num, x, y = _split(k)
        by_num.setdefault(num, []).append((k, fu, ref, x, y))

    def find(key):
        if key in ks:
            return key
        fu, ref, num, x, y = _split(key)
        near = [c for c in by_num.get(num, []) if abs(c[3] - x) <= TOL_UM and abs(c[4] - y) <= TOL_UM]
        for same in (lambda c: c[1] == fu and c[2] == ref, lambda c: c[1] == fu, lambda c: c[2] == ref):
            hit = [c[0] for c in near if same(c)]
            if len(hit) == 1:
                return hit[0]
        return None
    return find


def designer_list(raw, suite_board, timeout: float = TIMEOUT_S) -> dict:
    """The frozen required list of a suite board from the designer's routed board (zones without a stored fill
    filled first). Groups keep only pads that exist on the suite board on the same net."""
    d = clusters(raw, fill_unfilled=True, timeout=timeout)
    s = clusters(suite_board, timeout=timeout)
    if not d["ok"]:
        raise ConnError(f"{Path(raw).name}: KiCad check failed {d['check']}")
    snet = {}
    for p in s["pads"]:  # copies of one pad (same footprint, number, spot) on one net are one pad
        if p["net"] and snet.setdefault(p["key"], p["net"]) != p["net"]:
            raise ConnError(f"{Path(suite_board).name}: pad key {p['key']} on two nets")
    find = matcher(snet)
    # a suite pad that two different designer pads match (old boards repeat references; the suite build renamed
    # them) is ambiguous: those designer pads are left out of every group, and counted
    src = {}
    for p in d["pads"]:
        if p["net"] and (k := find(p["key"])) is not None:
            src.setdefault(k, set()).add(p["key"])
    ambiguous = {k for k, v in src.items() if len(v) > 1}
    groups, req_all, open_, before = [], 0, 0, 0
    for net, gs in sorted(d["nets"].items()):
        n = sum(len(g) for g in gs)
        if n == 0:
            continue
        before += n - 1
        req_all += n - len(gs)
        open_ += len(gs) - 1
        for g in gs:
            kept = set()
            for i in g:
                k = find(d["pads"][i]["key"])
                if k is not None and k not in ambiguous and snet[k] == net:
                    kept.add(k)
            if len(kept) > 1:
                groups.append(sorted(kept))
    used = [k for g in groups for k in g]
    if len(set(used)) != len(used):
        raise ConnError(f"{Path(suite_board).name}: a suite pad in two groups")
    return {"version": 1, "kicad": d["kicad"],
            "key": "footprint uuid|reference|pad number|frame position x,y um (suite board)",
            "counts": {"pads_minus_1": before, "required_all": req_all, "designer_open": open_,
                       "required_suite_nets": sum(len(g) - 1 for g in groups),
                       "designer_pads_ambiguous": sum(len(src[k]) for k in ambiguous)},
            "check": d["check"], "groups": groups}


ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "runs" / "fixtures"


def raw_board(bid: str) -> Path:
    """The designer's routed board of a suite board id (fixture = id without its "pcbench__" prefix)."""
    return FIXTURES / (bid[len("pcbench__"):] if bid.startswith("pcbench__") else bid) / "raw.kicad_pcb"


def write_list(bid: str, inp, out_dir) -> dict:
    """Write <out_dir>/<bid>/input.required.json for the suite board `inp`; returns its counts."""
    import hashlib

    raw = raw_board(bid)
    lst = designer_list(raw, inp)
    lst = {"version": lst["version"], "board": bid,
           "source": str(raw.relative_to(ROOT)), "source_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
           **{k: v for k, v in lst.items() if k != "version"}}
    p = Path(out_dir) / bid / ("input" + REQUIRED_SUFFIX)
    p.write_text(json.dumps(lst, indent=0) + "\n")
    return {"id": bid, **lst["counts"], "filled": lst["check"]["filled"]}


def required_of(input_board) -> dict | None:
    """The frozen list beside an input (<stem>.required.json), None if there is none."""
    p = Path(input_board).with_suffix(REQUIRED_SUFFIX)
    if not p.is_file():
        return None
    d = json.loads(p.read_text())
    if not (isinstance(d, dict) and isinstance(d.get("groups"), list) and isinstance(d.get("counts"), dict)):
        raise ConnError(f"{p.name}: not a required list (groups, counts)")
    return d


def score(req: dict, routed: dict) -> dict:
    """T2 over the designer's groups on the routed (legal) board's groups."""
    where = {}
    for gs in routed["nets"].values():
        for gi, g in enumerate(gs):
            for i in g:
                where[routed["pads"][i]["key"]] = (routed["pads"][i]["net"], gi)
    find = matcher(where)
    made, missing = 0, 0
    for g in req["groups"]:
        seen = set()
        for k in g:
            m = find(k)
            if m is None:
                missing += 1
                seen.add(("missing", k))
            else:
                seen.add(where[m])
        made += len(g) - len(seen)
    need = req["counts"]["required_suite_nets"]
    if need != sum(len(g) - 1 for g in req["groups"]):
        raise ConnError("required list: counts do not match its groups")
    return {"T2": 1.0 if need == 0 else made / need, "made": made, "required_suite_nets": need,
            "required_all": req["counts"]["required_all"], "designer_open": req["counts"]["designer_open"],
            "pads_not_found": missing}
