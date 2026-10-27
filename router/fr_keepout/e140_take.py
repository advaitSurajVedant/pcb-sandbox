"""E140 take-back (switch PCB_E140_ARM=T|U, after the E136 plan, before Freerouting). KiCad's python (pcbnew + tools/autopsy.py).
Usage: e140_take <plan.kicad_pcb> <T|U> [--dry]   Edits the plan in place (not with --dry); prints one JSON line.
T = remove the tracks and vias of every planned net (copper the plan added) whose segments cross the straight pad-to-pad line of any
connection the plan left open (other net). U = T plus every planned net running beside a removed net (same layer, within 1 mm) for
over half of its length. Open connections = autopsy.ratsnest on the plan board; planned copper = tracks/vias whose uuid is not in the input."""
import importlib.util
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _autopsy():
    s = importlib.util.spec_from_file_location("autopsy_mod", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(s)
    sys.modules["autopsy_mod"] = m
    s.loader.exec_module(m)
    return m


def _cross(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def _pt_seg(px, py, s):
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


def take(plan, arm, inp=None, dry=False):
    import pcbnew
    A = _autopsy()
    inp = inp or str(Path(plan).resolve().parents[1] / "in" / "input.kicad_pcb")
    b0 = pcbnew.LoadBoard(str(inp))
    old = {t.m_Uuid.AsString() for t in b0.GetTracks()}
    b = pcbnew.LoadBoard(str(plan))
    mm = pcbnew.ToMM
    segs = defaultdict(list)   # net name -> [(layer, x1, y1, x2, y2)]
    items = defaultdict(list)
    for t in b.GetTracks():
        if t.m_Uuid.AsString() in old:
            continue
        n = t.GetNetname()
        items[n].append(t)
        if t.Type() == pcbnew.PCB_TRACE_T:
            p, q = t.GetStart(), t.GetEnd()
            segs[n].append((t.GetLayer(), mm(p.x), mm(p.y), mm(q.x), mm(q.y)))
    left = A.ratsnest(A.parse_board(str(plan)))
    st = {"left": len(left), "planned_nets": len(items), "planned_items": sum(map(len, items.values()))}
    rem = set()
    for n, ss in segs.items():
        for ln in left:
            if ln[4] == items[n][0].GetNetCode():
                continue
            a, c = (ln[0], ln[1]), (ln[2], ln[3])
            if any(_cross(a, c, (s[1], s[2]), (s[3], s[4])) for s in ss):
                rem.add(n)
                break
    st["T_nets"] = len(rem)
    if arm == "L":   # E149: take back planned nets whose learned one-layer probability is below the threshold fixed before the run
        import os
        pr = json.load(open(os.environ["PCB_E149_P"]))
        thr = float(os.environ["PCB_E149_THR"])
        rem = {n for n in items if n in pr and pr[n] < thr}   # a planned net the model has no row for stays
        st["L_unscored"] = sum(1 for n in items if n not in pr)
        st["L_thr"] = thr
        st["sel_nets"] = len(rem)
    if arm == "N" or arm[:1] in ("K", "M"):
        rem = set()
        uids = {n: {t.m_Uuid.AsString() for t in items[n]} for n in items}
        code = {n: items[n][0].GetNetCode() for n in items}   # autopsy's net id = KiCad net code
        crossing = []   # per left connection: {layer: set(nets crossing its line on that layer)}
        for ln in left:
            a, c = (ln[0], ln[1]), (ln[2], ln[3])
            per = defaultdict(set)
            for n, ss in segs.items():
                if code[n] == ln[4]:
                    continue
                for s_ in ss:
                    if _cross(a, c, (s_[1], s_[2]), (s_[3], s_[4])):
                        per[s_[0]].add(n)
            crossing.append(per)
        if arm == "N":   # one free lane per left connection: the layer with fewest crossers (layers with none cost nothing)
            layers = {s_[0] for ss in segs.values() for s_ in ss}
            for per in crossing:
                if per:
                    rem |= min((per.get(l_, set()) for l_ in layers), key=len)
        else:   # K<pct>: rank nets by left connections crossed; take back from the top until pct% of planned connections are gone
            pct = float(arm[1:] or 25)   # K<pct> ranks by crossings; M<pct> (E153) by the one-layer model: lowest probability goes back first
            # planned connections = open ones on the plan board with every planned wire removed, minus those left (independent of how the input parses)
            import tempfile
            tmp = str(Path(tempfile.mkdtemp()) / "w.kicad_pcb")
            for n in items:
                for t in items[n]:
                    b.Remove(t)
            pcbnew.SaveBoard(tmp, b)
            for n in items:
                for t in items[n]:
                    b.Add(t)
            tot = len(A.ratsnest(A.parse_board(tmp))) - len(left)
            score = defaultdict(int)
            for per in crossing:
                for n in set().union(*per.values()) if per else ():
                    score[n] += 1

            def weight_of(n):   # connections taken back when this net's planned copper alone goes (trial on a fresh load)
                for t in items[n]:
                    b.Remove(t)
                pcbnew.SaveBoard(tmp, b)
                for t in items[n]:
                    b.Add(t)
                return len(A.ratsnest(A.parse_board(tmp))) - len(left)
            gone = 0
            cap = pct / 100.0 * tot
            order = sorted(score, key=lambda k_: -score[k_])
            if arm[0] == "M":   # E153: same share and same greedy cap, ranked by model probability (unscored nets last); every planned net is a candidate
                import os
                pr = json.load(open(os.environ["PCB_E149_P"]))
                st["M_unscored"] = sum(1 for n in items if n not in pr)
                order = sorted(items, key=lambda k_: (pr.get(k_, 1.0), -score.get(k_, 0)))
            for n in order:   # greedy; skip a net that would pass the cap
                if gone >= cap:
                    break
                w = weight_of(n)
                if gone + w <= cap:
                    rem.add(n)
                    gone += w
            st["K_planned_total"] = tot
        st["sel_nets"] = len(rem)
    if arm == "U":
        remsegs = [s for n in rem for s in segs[n]]
        for n, ss in segs.items():
            if n in rem:
                continue
            tot = near = 0.0
            for s in ss:
                L = math.hypot(s[3] - s[1], s[4] - s[2])
                if L == 0:
                    continue
                k = max(1, int(L / 0.5))
                hit = 0
                for i in range(k):
                    f = (i + 0.5) / k
                    x, y = s[1] + f * (s[3] - s[1]), s[2] + f * (s[4] - s[2])
                    if any(r[0] == s[0] and _pt_seg(x, y, r[1:]) <= 1.0 for r in remsegs):
                        hit += 1
                tot += L
                near += L * hit / k
            if tot and near > 0.5 * tot:
                rem.add(n)
        st["U_nets"] = len(rem)
    st["removed_items"] = sum(len(items[n]) for n in rem)
    st["nets"] = sorted(rem)[:40]
    if dry:
        st["nets_all"] = sorted(rem)
    for n in rem:
        for t in items[n]:
            b.Remove(t)
    if not dry:
        pcbnew.SaveBoard(str(plan), b)
        after_path = str(plan)
    else:
        import tempfile
        after_path = str(Path(tempfile.mkdtemp()) / "after.kicad_pcb")
        pcbnew.SaveBoard(after_path, b)
    after = A.ratsnest(A.parse_board(after_path))
    st["left_after"] = len(after)
    st["planned_connections_removed"] = len(after) - len(left)
    return st


if __name__ == "__main__":
    a = sys.argv[1:]
    res = json.dumps(take(a[0], a[1], dry="--dry" in a))
    sys.stdout.write("\n" + res + "\n")
    sys.stdout.flush()
    import os
    os._exit(0)   # skips pcbnew's swig leak report on exit, which would bury the line
