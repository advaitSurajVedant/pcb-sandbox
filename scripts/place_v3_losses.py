"""pcb-3wt: one row per connection placement-v3 still loses (informational).
usage: python3 scripts/place_v3_losses.py BOARD [BOARD ...]   -> appends rows to runs/builder/place-v3-losses/lost.jsonl
(one board summary JSON line per board printed). Reads runs/builder/placement-v3/routed/BOARD (v3 route, v19, 300 s,
seed 0) and the control runs/builder/pl/routed/BOARD (reference placement, same commit/budget/seed)."""
import copy
import json
import math
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr  # noqa: E402

V3 = ROOT / "runs/builder/placement-v3/routed"
REF = ROOT / "runs/builder/pl/routed"
OUT = ROOT / "runs/builder/place-v3-losses"
PADRE = re.compile(r"[Pp]ad (\S+) \[(.*)\] of (\S+?)(?: on .*)?$")


def drc_report(tree, inp, td, tag):
    p = metrics._write(tree, td / f"{tag}.kicad_pcb")
    return drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)


def analyse(inp, out, td):
    """-> dict(pre=[items pairs], legal=[pairs], deleted={uuid:kinds}, tree=legal tree, raw_unc, rounds)"""
    tree = sexpr.parse_file(out)
    metrics._normalize_uuids(tree)
    r = drc_report(tree, inp, td, "raw")
    pre = r["report"].get("unconnected_items") or []
    floor, old = metrics.width_floor(inp), metrics.track_keys(sexpr.parse_file(inp))
    legal = copy.deepcopy(tree)
    own = metrics.own_checks(tree, floor, old)
    bad = metrics._bad_uuids(r["report"]) | {o["uuid"] for o in own if o["uuid"]}
    kinds = {}
    vt = {}
    for v in r["report"].get("violations") or []:
        for it in v.get("items") or []:
            vt.setdefault(it.get("uuid"), set()).add(v["type"])
    for o in own:
        vt.setdefault(o["uuid"], set()).add(o["type"])
    rounds = 0
    while True:
        cu = {geom.uuid_of(c) for c in geom.copper(legal)}
        bc = bad & cu
        zones = {geom.uuid_of(z) for z in sexpr.children(legal, "zone") if any(sexpr.head(c) in geom.FILL_KINDS for c in z)}
        bz = bad & zones
        if not bc and not bz:
            break
        rounds += 1
        for u in bc:
            kinds[u] = sorted(vt.get(u, {"?"}))
        legal[:] = [c for c in legal if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bc)]
        for z in sexpr.children(legal, "zone"):
            if geom.uuid_of(z) in bz:
                z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS]
        rr = drc_report(legal, inp, td, f"legal{rounds}")
        vt = {}
        for v in rr["report"].get("violations") or []:
            for it in v.get("items") or []:
                vt.setdefault(it.get("uuid"), set()).add(v["type"])
        bad = metrics._bad_uuids(rr["report"]) | {o["uuid"] for o in metrics.own_checks(legal, floor, old) if o["uuid"]}
    fin = pre if rounds == 0 else drc_report(legal, inp, td, "final")["report"].get("unconnected_items") or []
    return {"pre": pre, "legal": fin, "deleted": kinds, "tree": legal, "raw_n": r["unconnected"], "rounds": rounds}


def resolve(item, pads):
    """pad (ref, number, net) of a DRC item description; non-pad items -> nearest same-net pad by position."""
    d = item.get("description", "")
    m = PADRE.search(d)
    if m:
        return (m.group(3), m.group(1), m.group(2)), False
    m = re.search(r"\[(.*?)\]", d)
    net = m.group(1) if m else ""
    pos = item.get("pos", {})
    best = min((p for p in pads if p.net == net), default=None,
               key=lambda p: (p.x - pos.get("x", 0)) ** 2 + (p.y - pos.get("y", 0)) ** 2)
    return ((best.ref, best.number, net) if best else (d[:40], "?", net)), True


def pairs_of(unc, pads):
    out = []
    for u in unc:
        its = u.get("items", [])
        if len(its) < 2:
            continue
        (a, ra), (b, rb) = resolve(its[0], pads), resolve(its[1], pads)
        out.append({"a": a, "b": b, "net": a[2], "resolved": ra or rb})
    return out


def side(p):
    ly = set(p.layers)
    if "*.Cu" in ly or ("F.Cu" in ly and "B.Cu" in ly):
        return "FB"
    return "F" if "F.Cu" in ly else "B" if "B.Cu" in ly else "?"


def pad_box(p):
    w, h = (p.h, p.w) if int(round(p.angle)) % 180 == 90 else (p.w, p.h)
    return (p.x - w / 2, p.y - h / 2, p.x + w / 2, p.y + h / 2)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def box_dist(px, py, bx):
    dx = max(bx[0] - px, 0, px - bx[2])
    dy = max(bx[1] - py, 0, py - bx[3])
    return math.hypot(dx, dy)


def rules(inp):
    pro = json.load(open(Path(inp).with_suffix(".kicad_pro")))
    c = pro["net_settings"]["classes"][0]
    return c.get("track_width", 0.25), c.get("clearance", 0.2), c.get("via_diameter", 0.8)


class Copper:
    def __init__(self, tree):
        nm = geom.netmap(tree)
        self.segs = []  # (layer, ax, ay, bx, by, halfwidth, net)
        self.vias = []  # (x, y, half, net)
        for c in geom.copper(tree):
            h = sexpr.head(c)
            net = geom.net_of(c, nm)
            if h == "segment":
                s, e, w = sexpr.find(c, "start"), sexpr.find(c, "end"), sexpr.find(c, "width")
                ly = sexpr.find(c, "layer")[1]
                self.segs.append((ly, float(s[1]), float(s[2]), float(e[1]), float(e[2]), float(w[1]) / 2, net))
            elif h == "via":
                a, sz = sexpr.find(c, "at"), sexpr.find(c, "size")
                self.vias.append((float(a[1]), float(a[2]), float(sz[1]) / 2, net))
        self.pads = geom.pads(tree, nm)
        self.pboxes = [(p, pad_box(p)) for p in self.pads]

    def clearance_to_other(self, x, y, layer, net):
        """min distance from point to other-net copper edge on layer (negative = inside); inf if none near"""
        best = 1e9
        for ly, ax, ay, bx, by, hw, n in self.segs:
            if ly == layer and n != net:
                best = min(best, seg_dist(x, y, ax, ay, bx, by) - hw)
        for vx, vy, hr, n in self.vias:
            if n != net:
                best = min(best, math.hypot(x - vx, y - vy) - hr)
        for p, bx in self.pboxes:
            if p.net != net and (side(p) == "FB" or layer.startswith(side(p))):
                best = min(best, box_dist(x, y, bx))
        return best

    def touches(self, p):
        bx = pad_box(p)
        for ly, ax, ay, bx2, by, hw, n in self.segs:
            if n == p.net and (min(box_dist(ax, ay, bx), box_dist(bx2, by, bx)) <= hw + 1e-6):
                return True
        return any(n == p.net and box_dist(vx, vy, bx) <= hr + 1e-6 for vx, vy, hr, n in self.vias)


def escape_blocked(cu, p, tw, clr):
    """m1: on every layer of the pad, all four axis directions have a free gap below tw+2*clr to a neighbour pad of another net."""
    need = tw + 2 * clr
    bx = pad_box(p)
    for layer in ("F.Cu", "B.Cu"):
        sd = side(p)
        if not (sd == "FB" or layer.startswith(sd)):
            continue
        free_dir = 0
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            gap = 1e9
            for q, qb in cu.pboxes:
                if q is p or q.net == p.net or not (side(q) == "FB" or layer.startswith(side(q))):
                    continue
                # neighbour must overlap the pad's perpendicular extent widened by the track corridor
                if dx:
                    if qb[3] < bx[1] - need or qb[1] > bx[3] + need:
                        continue
                    g = (qb[0] - bx[2]) if dx > 0 else (bx[0] - qb[2])
                else:
                    if qb[2] < bx[0] - need or qb[0] > bx[2] + need:
                        continue
                    g = (qb[1] - bx[3]) if dy > 0 else (bx[1] - qb[3])
                if g >= -1e-9:
                    gap = min(gap, g)
            if gap >= need:
                free_dir += 1
        if free_dir:
            return False
    return True


def crossing_no_via(cu, a, b, tw, clr, via_d):
    """m2: both layers' straight corridor a-b crossed by other-net copper and no via-sized free spot in the corridor."""
    ax, ay, bx, by = a.x, a.y, b.x, b.y
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 0.1))
    net = a.net
    crossed = {}
    for layer in ("F.Cu", "B.Cu"):
        crossed[layer] = any(cu.clearance_to_other(ax + (bx - ax) * i / n, ay + (by - ay) * i / n, layer, net)
                             < tw / 2 + clr for i in range(1, n))
    if not all(crossed.values()):
        return False, crossed, None
    nx, ny = (-(by - ay) / L, (bx - ax) / L) if L else (0, 1)
    wcorr = tw / 2 + clr
    for i in range(1, int(L / 0.25) + 1):
        for off in (-wcorr, 0, wcorr):
            x, y = ax + (bx - ax) * i * 0.25 / L + nx * off, ay + (by - ay) * i * 0.25 / L + ny * off
            if all(cu.clearance_to_other(x, y, ly, net) >= via_d / 2 + clr for ly in ("F.Cu", "B.Cu")):
                return False, crossed, (round(x, 2), round(y, 2))
    return True, crossed, None


def fr_log(d):
    """freerouting.log: final unrouted, stage seconds, timeout, unrouted at last two passes"""
    lg = Path(d) / "fr-work/freerouting.log"
    res = {"passes": [], "timeout": False, "stage_s": None, "final_unrouted": None}
    if not lg.exists():
        return res
    for ln in open(lg):
        m = re.search(r"pass #(\d+).*\((\d+) unrouted", ln)
        if m:
            res["passes"].append(int(m.group(2)))
        m = re.search(r"Auto-routing stage completed(?: with (\w+))?: started with \d+ unrouted nets?, completed in ([\d.]+) seconds.*?\((\d+) unrouted", ln)
        if m:
            res["timeout"] = m.group(1) == "timeout"
            res["stage_s"] = float(m.group(2))
            res["final_unrouted"] = int(m.group(3))
    return res


def main(boards):
    import os
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))  # CPUs 8-15,24-31 (brief)
    OUT.mkdir(parents=True, exist_ok=True)
    for b in boards:
        with tempfile.TemporaryDirectory(prefix="pv3l-") as t:
            td = Path(t)
            v3in, v3out = V3 / b / "input.kicad_pcb", V3 / b / "out.kicad_pcb"
            a = analyse(v3in, v3out, td)
            tw, clr, via_d = rules(v3in)
            cu = Copper(a["tree"])
            P = {(p.ref, p.number): p for p in cu.pads}
            pre_pairs = pairs_of(a["pre"], cu.pads)
            leg_pairs = pairs_of(a["legal"], cu.pads)
            pre_cnt = {}
            for r in pre_pairs:
                pre_cnt[r["net"]] = pre_cnt.get(r["net"], 0) + 1
            # reference control: connected on routed reference?
            rin, rout = REF / b / "input.kicad_pcb", REF / b / "out.kicad_pcb"
            ref_ok = rin.exists() and rout.exists()
            rnets, rpads = set(), set()
            if ref_ok:
                ra = analyse(rin, rout, td)
                rpairs = pairs_of(ra["legal"], geom.pads(ra["tree"]))
                rnets = {r["net"] for r in rpairs}
                rpads = {x[:2] for r in rpairs for x in (r["a"], r["b"])}
            log = fr_log(V3 / b)
            falling = len(log["passes"]) >= 2 and log["passes"][-1] < log["passes"][-2]
            seen = {}
            rows = []
            for r in leg_pairs:
                n = seen.get(r["net"], 0)
                seen[r["net"]] = n + 1
                cls = "U" if n < pre_cnt.get(r["net"], 0) else "D"
                pa, pb = P.get(r["a"][:2]), P.get(r["b"][:2])
                row = {"board": b, "net": r["net"], "pad_a": "%s.%s" % r["a"][:2], "pad_b": "%s.%s" % r["b"][:2],
                       "resolved_from_non_pad": r["resolved"]}
                if pa and pb:
                    ends = int(cu.touches(pa)) + int(cu.touches(pb))
                    row.update(side_a=side(pa), side_b=side(pb), dist_mm=round(math.hypot(pa.x - pb.x, pa.y - pb.y), 2),
                               ends_with_copper=ends)
                    if cls == "U" and ends == 1:
                        cls = "P"
                    row["class"] = cls
                    dk = sorted({k for u, ks in a["deleted"].items() for k in ks})
                    if cls == "D":
                        row["mechanism"], row["evidence"] = "m4", {"deleted_kinds": dk, "n_deleted": len(a["deleted"])}
                    else:
                        m1 = [escape_blocked(cu, p, tw, clr) for p in (pa, pb)]
                        if any(m1):
                            row["mechanism"], row["evidence"] = "m1", {"blocked_a_b": m1}
                        else:
                            m2, crossed, spot = crossing_no_via(cu, pa, pb, tw, clr, via_d)
                            if m2:
                                row["mechanism"], row["evidence"] = "m2", {"crossed": crossed}
                            elif log["timeout"] and falling:
                                row["mechanism"], row["evidence"] = "m3", {"passes_tail": log["passes"][-3:]}
                            else:
                                row["mechanism"] = "m5"
                                row["evidence"] = {"crossed": crossed, "via_spot": spot, "timeout": log["timeout"],
                                                   "passes_tail": log["passes"][-3:]}
                else:
                    row.update(**{"class": cls, "mechanism": "m5", "evidence": "pad not resolved"})
                if ref_ok:
                    row["connected_on_reference"] = bool(r["net"] not in rnets or not ({r["a"][:2], r["b"][:2]} & rpads))
                else:
                    row["connected_on_reference"] = None
                rows.append(row)
            with open(OUT / "lost.jsonl", "a") as f:
                for row in rows:
                    f.write(json.dumps(row) + "\n")
            cls_c, mech_c = {}, {}
            for row in rows:
                cls_c[row["class"]] = cls_c.get(row["class"], 0) + 1
                mech_c[row["mechanism"]] = mech_c.get(row["mechanism"], 0) + 1
            summ = {"board": b, "lost": len(rows), "scorer_unconnected_legal": len(a["legal"]), "raw_unconnected": a["raw_n"],
                    "pre_pairs": len(pre_pairs), "deleted_items": len(a["deleted"]), "classes": cls_c, "mechanisms": mech_c,
                    "fr_final_unrouted": log["final_unrouted"], "fr_stage_s": log["stage_s"], "fr_timeout": log["timeout"],
                    "pass_tail": log["passes"][-3:], "ref_ok": ref_ok,
                    "ref_unconnected": len(ra["legal"]) if ref_ok else None}
            with open(OUT / "boards.jsonl", "a") as f:
                f.write(json.dumps(summ) + "\n")
            print(json.dumps(summ))


if __name__ == "__main__":
    main(sys.argv[1:])
