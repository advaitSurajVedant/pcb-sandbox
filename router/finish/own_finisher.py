"""E252: own-search finisher stage after the router's last stage. OFF by default (flag PCB_OWN_FINISHER=1, see enabled()).
Round 1: lay every open connection (shortest first) with the two-layer grid search of router/learn/viaspot/maze_finisher.py,
keep a wire only if a batch KiCad DRC shows no new shorts and no new errors. Round 2: retry the misses with a bigger search
cap and margin. Round 3: misses found when searched alone on the original board are laid first, the kept wires re-laid after
them; kept only if the count of kept wires rises. Width is the net's own width (never narrower: narrower is a width-rule error).
finish(routed, inp, out_dir, rounds=1, budget_s=600) (E269: r4=True adds round 4, the misses on a quarter-track-pitch grid, keep-only-clean; E252 step 1: rounds 2+3 added 12 < 15, so round 1 only by default) -> dict with "final" (path), "kept" ([r1, r2, r3]), opens, DRC."""
from __future__ import annotations

import os
import re
import time
from pathlib import Path

import router.learn.viaspot.maze_finisher as MF


def enabled() -> bool:
    return os.environ.get("PCB_OWN_FINISHER", "0") == "1"


def _key(o):
    return (o["net"], tuple(o["a"]), tuple(o["b"]))


def _batch(routed, inp, order, out, bt0, before0, deadline, big=False, fine=False):
    """Lay `order` on `routed` in that order, then DRC-filter. Returns (cand, kept_opens, found)."""
    from router.fr_keepout import last_pass
    out.mkdir(parents=True, exist_ok=True)
    old = (MF.MAX_EXPAND, MF.MARGINS, MF.FINE)
    MF.FINE = fine
    if big:
        MF.MAX_EXPAND, MF.MARGINS = 3000000, (8.0, 20.0, 40.0)
    try:
        F = MF.Finisher(routed, inp)
        txt = Path(routed).read_text()
        ids = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
        laid = []
        for o in order:
            if time.time() > deadline:
                break
            try:
                res = F.lay(o, None)
            except Exception:  # noqa: BLE001
                res = None
            if not res:
                continue
            F.paint(F.idx[o["net"]], res["w"], res["segs"], res["vias"])
            ls, uu = MF.lines_for(F, ids, o["net"], res)
            laid.append({"o": o, "lines": ls, "uuids": uu})
    finally:
        MF.MAX_EXPAND, MF.MARGINS, MF.FINE = old
    found, keep = len(laid), list(laid)
    cand = out / "cand.kicad_pcb"
    for _ in range(4):
        MF.write(routed, cand, [x["lines"] for x in keep])
        after, report, bt1 = last_pass._score(cand, inp)
        new_types = [t for t, n in bt1.items() if n > bt0.get(t, 0)]
        bad = MF.bad_uuids(report)
        drop = [x for x in keep if any(u in bad for u in x["uuids"])]
        if (after[0] <= before0[0] and after[2] <= before0[2] and not new_types) or not drop:
            break
        keep = [x for x in keep if x not in drop]
    MF.write(routed, cand, [x["lines"] for x in keep])
    return cand, [x["o"] for x in keep], found


def _opens(routed, inp):
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", Path(__file__).resolve().parents[2] / "tools/autopsy.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.autopsy(str(routed), str(inp))["list"]


def finish(routed, inp, out_dir, rounds=1, budget_s=600.0, opens=None, r4=False):
    from router.fr_keepout import last_pass
    t0 = time.time()
    deadline = t0 + budget_s
    out_dir = Path(out_dir)
    routed, inp = Path(routed), Path(inp)
    before0, _, bt0 = last_pass._score(routed, inp)
    if opens is None:
        opens = _opens(routed, inp)
    opens = sorted(opens, key=lambda o: o["length"])
    kept = []
    info = {"opens_before": before0[1], "n_opens": len(opens)}
    cur, kept_ops, _ = _batch(routed, inp, opens, out_dir / "r1", bt0, before0, deadline)
    kept.append(len(kept_ops))
    info["s1"] = round(time.time() - t0)
    kk = {_key(o) for o in kept_ops}
    miss = [o for o in opens if _key(o) not in kk]
    if rounds >= 2 and miss and time.time() < deadline:
        cur2, k2, _ = _batch(cur, inp, miss, out_dir / "r2", bt0, before0, deadline, big=True)
        kept.append(len(k2))
        if k2:
            cur = cur2
        kept_ops = kept_ops + k2
        kk = {_key(o) for o in kept_ops}
        miss = [o for o in opens if _key(o) not in kk]
    else:
        kept.append(0)
    info["s2"] = round(time.time() - t0)
    kept.append(0)
    if rounds >= 3 and miss and time.time() < deadline:
        F0 = MF.Finisher(routed, inp)
        old = (MF.MAX_EXPAND, MF.MARGINS)
        MF.MAX_EXPAND, MF.MARGINS = 3000000, (8.0, 20.0, 40.0)
        alone = []
        try:
            for o in miss:
                if time.time() > deadline:
                    break
                try:
                    if F0.lay(o, None):
                        alone.append(o)
                except Exception:  # noqa: BLE001
                    pass
        finally:
            MF.MAX_EXPAND, MF.MARGINS = old
        info["r3_alone"] = len(alone)
        if alone and time.time() < deadline:
            ak = {_key(o) for o in alone}
            rest = [o for o in opens if _key(o) not in ak]
            cur3, k3, _ = _batch(routed, inp, alone + rest, out_dir / "r3", bt0, before0, deadline, big=True)
            info["r3_total_kept"] = len(k3)
            if len(k3) > len(kept_ops):
                kept[2] = len(k3) - len(kept_ops)
                cur = cur3
    kept.append(0)
    if r4 and miss and time.time() < deadline:   # E269 round 4: misses again on a quarter-pitch grid, keep only clean
        cur4, k4, _ = _batch(cur, inp, miss, out_dir / "r4", bt0, before0, deadline, big=True, fine=True)
        kept[3] = len(k4)
        if k4:
            cur = cur4
    after, _, bt1 = last_pass._score(cur, inp)
    nt = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
    info.update(final=str(cur), kept=kept, opens_after=after[1], new_shorts=max(0, after[0] - before0[0]),
                new_drc=max(0, after[2] - before0[2]), new_types=nt, seconds=round(time.time() - t0))
    return info
