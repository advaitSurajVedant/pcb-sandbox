"""E134 s1: re-lay orders on wire-blocked opens. usage (system python): e134_relay.py <short> <budget_s> [n_random] [max_opens]
Per wire-blocked open (autopsy class 'wires'): window = open net + blocker nets + nets in the same parallel bundles (zone nets stay
fixed); rip the window's copper, re-lay every pad-to-pad (MST) connection with the E127 finisher (strict, legal A*), in an order.
Arms (each on its own evolving board): v40 (original track order), blocked (open net first), bundle (open net, then bundle groups),
best (all orders incl. n_random random ones tried per open; first full close in arm-priority order wins, else none).
A trial is accepted only if every window connection is laid. One KiCad DRC per arm at the end. Output runs/builder/e134/<short>.json"""
import glob
import json
import math
import os
import random
import shutil
import sys
import time
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("BUNDLE_SMOOTH_VIAS", "BUNDLE_SHIFT_VIAS", "BUNDLE_SHIFT_OWNVIA", "BUNDLE_REFILL", "BUNDLE_HOLES"):
    os.environ[k] = "1"
import pcbnew  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.bundle_finish.blocked import Model  # noqa: E402
from router.bundle_finish.lay import lay  # noqa: E402

AUT = ROOT + "/runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2/"
NAMES = {"PSLab": "kitspace_PSLab", "karabas-nano": "karabas-nano_karabas-nano-revB", "P8000": "P8000_WDC_Emulator"}
SCALE, CMIN, MM = F.SCALE, F.CMIN, 1e6
CAP = 8           # window nets at most (besides the open itself)
MAXP = 8          # nets with more pads stay fixed (power nets)
EXP = 400000


def _end(net, xy):
    for v in STUBS.values():
        if v[3] == net and math.dist(v[0], xy) < 0.05:
            return (v[1][0], v[1][1], v[2])
    return (xy[0], xy[1], None)


def zone_nets(b):
    return {z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()}


STUBS = {}
STUB = 1.6   # mm: the finisher cannot leave a fine-pitch pad itself (grid quantization), so a pad's short first wire stays


def stubs(b):
    """{id(track): (pad_xy, far_xy, layer)} for short tracks starting on a pad centre of their own net."""
    pads = {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            p = pd.GetPosition()
            pads.setdefault(pd.GetNetname(), []).append((p.x / MM, p.y / MM))
    out = {}
    for t in b.GetTracks():
        if t.GetClass() != "PCB_TRACK":
            continue
        n = t.GetNetname()
        a, e = t.GetStart(), t.GetEnd()
        A, E = (a.x / MM, a.y / MM), (e.x / MM, e.y / MM)
        if math.dist(A, E) > STUB:
            continue
        ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1
        for P, Q in ((A, E), (E, A)):
            if any(math.dist(P, q) < 0.02 for q in pads.get(n, [])):
                out[t.m_Uuid.AsString()] = (P, Q, ly, n)
    return out


def net_pads(b, net):
    out = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname() == net:
                p = pd.GetPosition()
                f, bk = pd.IsOnLayer(pcbnew.F_Cu), pd.IsOnLayer(pcbnew.B_Cu)
                out.append((p.x / MM, p.y / MM, None if (f and bk) else (0 if f else 1)))
    st = [v for v in STUBS.values() if v[3] == net]
    res = []
    for q in out:
        hit = [v for v in st if math.dist(v[0], q[:2]) < 0.02]
        res.append((hit[0][1][0], hit[0][1][1], hit[0][2]) if hit else q)
    return res


def mst(pads):
    if len(pads) < 2:
        return []
    inn, edges = {0}, []
    while len(inn) < len(pads):
        best = None
        for i in inn:
            for j in range(len(pads)):
                if j not in inn:
                    d = math.dist(pads[i][:2], pads[j][:2])
                    if best is None or d < best[0]:
                        best = (d, i, j)
        inn.add(best[2])
        edges.append((pads[best[1]], pads[best[2]]))
    return edges


def window_of(path, net, blockers, zn, npads):
    zn = set(zn) | {n for n, k in npads.items() if k > MAXP}
    m = Model(path, 1.0, 0.12, None)
    nets = [net] + [x for x in blockers if x != net]
    tr = {}   # bundle id -> nets
    for i, k in m.bundle.items():
        tr.setdefault(k, set()).add(m.items[i][3])
    first = {}
    for i, it in enumerate(m.items):
        if it[0] == "trk" and it[3] not in first:
            first[it[3]] = i
    core = [n for n in nets if n not in zn]
    ext = []
    for k, ns in tr.items():
        if ns & set(core) and len(ns) > 1:
            ext += [n for n in ns if n not in core and n not in zn and n not in ext]
    win = [n for n in (core + ext) if n != net][:CAP]
    fixed = [n for n in nets if n not in win]
    v40 = sorted(win, key=lambda n: first.get(n, 1e9))
    if net not in zn:
        pass
    bund = {}
    for i, k in m.bundle.items():
        n = m.items[i][3]
        if n in win:
            bund[n] = min(bund.get(n, k), k)
    return win, v40, bund, fixed


def trial(W, T, net, win, order, pad_cache, openc):
    """rip window nets in copy T of board W, lay connections net by net in `order`. Returns (laid, total)."""
    shutil.copyfile(W, T)
    F._sidecars(W, T)
    b = pcbnew.LoadBoard(str(T))
    ws = set(win)
    for t in list(b.GetTracks()):
        if t.GetNetname() in ws and t.m_Uuid.AsString() not in STUBS:
            b.RemoveNative(t)
    pcbnew.SaveBoard(str(T), b)
    del b
    conns = []
    for n in order:
        if n == "@open":
            conns.append((net, openc[0], openc[1]))
            continue
        for a, c in mst(pad_cache[n]):
            conns.append((n, a, c))
    xs = [p[0] for n in win for p in pad_cache[n]] + [openc[0][0], openc[1][0]]
    ys = [p[1] for n in win for p in pad_cache[n]] + [openc[0][1], openc[1][1]]
    box = (min(xs) - 4, min(ys) - 4, max(xs) + 4, max(ys) + 4)
    laid = 0
    for n, a, c in conns:
        m = Model(T, SCALE, CMIN, box)
        r = m.solve(n, a[:2], c[:2], EXP, a[2], c[2], strict=True)
        if r.get("reach") != "free":
            globals()["LAST"] = (n, a, c, {k: v for k, v in r.items() if k != "path"})
            return laid, len(conns)   # a close needs every connection: stop at the first one that fails
        lay(m.b, n, a[:2], c[:2], r["path"])
        pcbnew.SaveBoard(str(T), m.b)
        laid += 1
    return laid, len(conns)


def orders_for(net, win, v40, bund, nrand, rng):
    o = {"v40": v40 + ["@open"]}
    o["blocked"] = ["@open"] + v40
    groups = {}
    for n in v40:
        groups.setdefault(bund.get(n, 10 ** 9 + len(groups)), []).append(n)
    o["bundle"] = ["@open"] + [n for k in sorted(groups) for n in groups[k]]
    for i in range(nrand):
        l = list(win) + ["@open"]
        rng.shuffle(l)
        o["rand%d" % i] = l
    return o


def run(short, budget, nrand, maxopen):
    t0 = time.monotonic()
    a = json.load(open([x for x in glob.glob(AUT + "pcbench__*.json") if NAMES[short] in x][0]))
    O = ROOT + "/runs/builder/e134/"
    os.makedirs(O, exist_ok=True)
    src = ROOT + "/" + a["routed"]
    arms = ["v40", "blocked", "bundle", "best"]
    Wp = {}
    for arm in arms:
        Wp[arm] = Path(O + "%s.%s.kicad_pcb" % (short, arm))
        shutil.copyfile(src, Wp[arm])
        F._sidecars(src, Wp[arm])
    T = Path(O + "%s.tmp.kicad_pcb" % short)
    base_b = pcbnew.LoadBoard(src)
    zn = zone_nets(base_b)
    STUBS.update(stubs(base_b))
    npads = {}
    for fp in base_b.GetFootprints():
        for pd in fp.Pads():
            npads[pd.GetNetname()] = npads.get(pd.GetNetname(), 0) + 1
    todo = [it for it in a["list"] if it["class"] == "wires"][:maxopen]
    rng = random.Random(132)
    closes = {x: 0 for x in arms}
    rows = []
    per = budget / max(1, len(todo))
    for it in todo:
        net = it["net"]
        row = dict(net=net, blockers=it["blockers"], arms={})
        t1 = time.monotonic()
        for arm in arms:
            if time.monotonic() - t0 > budget:
                row["arms"][arm] = "timeout"
                continue
            W = Wp[arm]
            win, v40, bund, fixed = window_of(W, net, it["blockers"], zn, npads)
            row["fixed"] = fixed
            openc = tuple(_end(it["net"], it[k]) for k in ("a", "b"))
            pc = {n: net_pads(base_b, n) for n in win}
            od = orders_for(net, win, v40, bund, nrand if arm == "best" else 0, rng)
            names = list(od) if arm == "best" else [arm]
            res = {}
            win_ok = None
            for nm in names:
                if arm == "best" and time.monotonic() - t1 > 3 * per:
                    break
                laid, tot = trial(W, T, net, win, od[nm], pc, openc)
                res[nm] = [laid, tot]
                if laid == tot and tot > 0 and win_ok is None:
                    win_ok = nm
                    shutil.copyfile(T, W)
                    if arm == "best":
                        break
            if win_ok:
                closes[arm] += 1
            row["arms"][arm] = dict(win=len(win), res=res, closed=win_ok)
        row["s"] = round(time.monotonic() - t1)
        rows.append(row)
        json.dump(dict(rows=rows, closes=closes), open(O + short + ".part.json", "w"))
    out = dict(board=short, opens=len(todo), seconds=round(time.monotonic() - t0), closes=closes, rows=rows, drc={})
    base = F.drc(src)
    bk = F.vkeys(base)
    for arm in arms:
        F.refill(Wp[arm])
        r = F.drc(Wp[arm])
        c, u = F.counts(r)
        out["drc"][arm] = dict(unconnected=u, new=F.vdelta(F.vkeys(r), bk), base_unconnected=F.counts(base)[1])
    T.unlink(missing_ok=True)
    json.dump(out, open(O + short + ".json", "w"), indent=1)
    print(json.dumps(dict(board=short, closes=closes, drc=out["drc"], s=out["seconds"])))


if __name__ == "__main__":
    run(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 12, int(sys.argv[4]) if len(sys.argv) > 4 else 99)
