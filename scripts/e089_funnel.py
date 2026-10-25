"""E089 (measure only): per bus net, the first stage of the bundle core's own run that loses it.
/usr/bin/python3 scripts/e089_funnel.py <board>   -> runs/builder/e089/<board>.json (one line printed).
Wraps core stages from outside; changes no routing behaviour. Setup as scripts/e088_replay.py (arm0 input, 150 s)."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import pcbnew  # noqa: E402

from router import e077_ceiling as E  # noqa: E402
from router.bundle_core import core, stubs  # noqa: E402
from router.fr_keepout import lanes as L  # noqa: E402
import e088_replay as R  # noqa: E402

STAGES = ["not_in_core_conns", "not_in_ribbon", "no_corridor", "ribbon_not_laid", "lane_dropped_fanout",
          "dropped_clear_or_short", "ribbon_dropped_whole", "walls_off", "laid"]


def run(board):
    wd = R.DRY / board
    a0 = wd / "arm0" / "input.kicad_pcb"
    designer = pcbnew.LoadBoard(str(E.FIX / board / "raw.kicad_pcb"))
    clr = designer.GetDesignSettings().m_MinClearance / 1e6 or 0.2
    bus, _ = E.bus_nets(E.segs_of(designer), clr)
    rec = {"fail": set(), "dl": None, "pre": None}
    omk, odl, owh = stubs.make_pad_to_pad, L.draw_lanes, core.whole_bundles

    def mk(holder):
        f = omk(holder)

        def w(ck, poly, layer, net, a, b):
            r = f(ck, poly, layer, net, a, b)
            if r is None:
                rec["fail"].add((net, tuple(a), tuple(b)))
            return r
        return w

    def dl(*a, **k):
        r = odl(*a, **k)
        rec["dl"] = {ln["conn"] for ln in r[0]}
        return r

    def wh(rb, lanes, st):
        rec["pre"] = {ln["conn"] for ln in lanes}
        return owh(rb, lanes, st)
    stubs.make_pad_to_pad, L.draw_lanes, core.whole_bundles = mk, dl, wh
    try:
        cap = R.capture(a0)
    finally:
        stubs.make_pad_to_pad, L.draw_lanes, core.whole_bundles = omk, odl, owh
    rb, r, by_id = cap["rb"], cap["r"], {c["id"]: c for c in cap["conns"]}
    final = {ln["conn"] for ln in cap["lanes"]}
    group_of = {cid: gi for gi, g in enumerate(rb) for cid in g["conns"]}
    placed = {p["group"]: p for p in r["placed"]}
    left = set(r["left"])
    pre = rec["pre"] or set()
    failed = rec["fail"]
    stage, why = {}, {}
    for cid, c in by_id.items():
        if c["net"] not in bus:
            continue
        gi = group_of.get(cid)
        k1 = (c["net"], tuple(c["a"]), tuple(c["b"]))
        k2 = (c["net"], tuple(c["b"]), tuple(c["a"]))
        if cid in final:
            s = "laid"
        elif gi is None:
            s = "not_in_ribbon"
        elif gi in left:
            s = "no_corridor"
        elif cid not in pre:
            p = placed.get(gi)
            if p is not None and len(p["sides"]) < 4:
                s = "ribbon_not_laid"
            elif k1 in failed or k2 in failed:
                s = "lane_dropped_fanout"
            else:
                s = "dropped_clear_or_short"
        else:
            s = "ribbon_dropped_whole" if any(m not in pre for m in rb[gi]["conns"]) else "walls_off"
        stage[cid] = s
    for cid, s in stage.items():
        if s == "ribbon_dropped_whole":
            ms = Counter(stage.get(m, "other_net") for m in rb[group_of[cid]]["conns"] if m not in pre)
            why[cid] = ms.most_common(1)[0][0] if ms else "?"
    nets = {n: [] for n in bus}
    for cid, s in stage.items():
        nets[by_id[cid]["net"]].append(s)
    net_stage = {}
    for n, ss in nets.items():
        bad = [s for s in ss if s != "laid"]
        net_stage[n] = min(bad, key=STAGES.index) if bad else ("laid" if ss else "not_in_core_conns")
    keys = ("dropped_stub", "dropped_clear", "short", "corridors_placed", "corridors_left", "left_reasons", "ribbons_whole")
    res = dict(board=board, bus_nets=len(bus), conns=len(stage),
               nets_per_stage={s: sum(1 for v in net_stage.values() if v == s) for s in STAGES},
               conns_per_stage={s: sum(1 for v in stage.values() if v == s) for s in STAGES},
               whole_reason=dict(Counter(why.values())),
               core_stats={k: cap["st"].get(k) for k in keys},
               fanout_pads=[[list(by_id[c]["a"]), list(by_id[c]["b"]), by_id[c]["net"]]
                            for c, s in stage.items() if s == "lane_dropped_fanout"])
    res["nets_with_any_conn_laid"] = sum(1 for ss in nets.values() if "laid" in ss)
    assert sum(res["nets_per_stage"].values()) == len(bus)
    out = ROOT / "runs/builder/e089"
    out.mkdir(parents=True, exist_ok=True)
    (out / (board + ".json")).write_text(json.dumps(res))
    print(board, res["nets_per_stage"], res["whole_reason"])


if __name__ == "__main__":
    run(sys.argv[1])
