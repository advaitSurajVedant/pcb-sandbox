"""E127 s1: bundle-shift candidates per open: arm first (first DRC-clean candidate, as E066) or best (try all, keep the
best by unconnected drop then fewest wires moved). usage (system python): e127_finish.py <short> <budget_s> <first|best>.
Logs every candidate to runs/builder/e127/<arm>/<short>.events.json; summary json beside it."""
import collections
import glob
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("BUNDLE_SMOOTH_VIAS", "BUNDLE_DUMP_REJECTS", "BUNDLE_SHIFT_VIAS", "BUNDLE_SHIFT_OWNVIA", "BUNDLE_REFILL", "BUNDLE_HOLES"):
    os.environ[k] = "1"
import pcbnew  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.bundle_finish.blocked import Model  # noqa: E402
from router.bundle_finish.lay import lay  # noqa: E402
from router.bundle_finish.shift import shift_bundle  # noqa: E402

AUT = ROOT + "/runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2/"
NAMES = {"PSLab": "kitspace_PSLab", "karabas-nano": "karabas-nano_karabas-nano-revB", "P8000": "P8000_WDC_Emulator"}
# 20 shifts: distance x side x chain depth (1 = the blocking bundle only, 3 = also the neighbours it runs into)
CANDS = [(d, sg, ch) for ch in (1, 3) for d in (0.1, 0.15, 0.25, 0.35, 0.5) for sg in (1, -1)]
SCALE, CMIN = F.SCALE, F.CMIN


def solve(m, net, ia, ib):
    A, Bq = F._ends(m.b, ia, ib)
    if not A or not Bq:
        return None, None, None
    return A, Bq, m.solve(net, A[:2], Bq[:2], 1500000, A[2], Bq[2])


def run(short, budget, arm):
    t0 = time.monotonic()
    a = json.load(open([x for x in glob.glob(AUT + "pcbench__*.json") if NAMES[short] in x][0]))
    O = "%s/runs/builder/e127/%s/" % (ROOT, arm)
    os.makedirs(O, exist_ok=True)
    src = ROOT + "/" + a["routed"]
    work = Path(O + short + ".kicad_pcb")
    tmp = Path(str(work) + ".n.kicad_pcb")
    shutil.copyfile(src, work)
    F._sidecars(src, work)
    F.refill(work)
    base = F.drc(work)
    cur, cu = F.counts(base)
    bu0 = cu
    ev = []
    for net, ia, ib in F.opens(base):
        if time.monotonic() - t0 > budget:
            break
        A, Bq, r = solve(Model(work, SCALE, CMIN, None), net, ia, ib)
        if r is None:
            continue
        if r["reach"] in ("walled", "capped"):
            ev.append(dict(net=net, reach=r["reach"], cand=None))
            continue
        cands = [(0.0, 0, 1)] if r["reach"] == "free" else CANDS
        results = []
        for (d, sg, ch) in cands:
            if time.monotonic() - t0 > budget:
                break
            m = Model(work, SCALE, CMIN, None)
            A, Bq, r = solve(m, net, ia, ib)
            moved = 0
            if d:
                done = set(r["members"])
                moved = shift_bundle(m.b, r["members"], d, sg)
                for _ in range(1, ch):
                    pcbnew.SaveBoard(str(tmp), m.b)
                    F._sidecars(work, tmp)
                    m = Model(tmp, SCALE, CMIN, None)
                    A, Bq, r = solve(m, net, ia, ib)
                    nxt = [u for u in r["members"] if u not in done] if r["reach"] == "bundle" else []
                    if not nxt:
                        break
                    done |= set(nxt)
                    moved += shift_bundle(m.b, nxt, d, sg)
                pcbnew.SaveBoard(str(tmp), m.b)
                F._sidecars(work, tmp)
                m = Model(tmp, SCALE, CMIN, None)
                A, Bq, r = solve(m, net, ia, ib)
            rec = dict(net=net, cand=[d, sg, ch], moved=moved, reach=r["reach"], ok=False)
            if r["reach"] == "free":
                lay(m.b, net, A[:2], Bq[:2], r["path"])
                cp = Path(O + short + ".c%d.kicad_pcb" % len(results))
                pcbnew.SaveBoard(str(cp), m.b)
                F._sidecars(work, cp)
                F.refill(cp)
                nc, nu = F.counts(F.drc(cp))
                worse = {k: v for k, v in nc.items() if v > cur.get(k, 0)}
                rec.update(ok=(not worse and nu < cu), unconn=nu, worse=worse)
                results.append((rec, cp, nc, nu))
            ev.append(rec)
            if rec["ok"] and arm == "first":
                break
        good = [x for x in results if x[0]["ok"]]
        if good:
            pick = good[0] if arm == "first" else min(good, key=lambda x: (x[3], x[0]["moved"]))
            shutil.copyfile(pick[1], work)
            cur, cu = pick[2], pick[3]
            ev.append(dict(net=net, picked=pick[0]["cand"], nok=len(good), unconn=cu))
        for x in results:
            x[1].unlink(missing_ok=True)
    json.dump(ev, open(O + short + ".events.json", "w"))
    by = collections.defaultdict(list)
    for e in ev:
        by[e["net"]].append(e)
    out = {}
    for it in a["list"]:
        evs = by.get(it["net"], [])
        o = "freed" if any("picked" in e for e in evs) else ("none_ok" if any(e.get("reach") == "free" for e in evs) else "not_freed")
        out.setdefault(it["class"], collections.Counter())[o] += 1
    rs = dict(board=short, arm=arm, before=bu0, after=cu, seconds=round(time.monotonic() - t0),
              by_class={k: dict(v) for k, v in out.items()}, nok_per_freed=[e["nok"] for e in ev if "picked" in e])
    json.dump(rs, open(O + short + ".json", "w"), indent=1)
    print(json.dumps(rs))


run(sys.argv[1], float(sys.argv[2]), sys.argv[3])
