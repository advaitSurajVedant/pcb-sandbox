"""E419 s2: per square wi, the ladder (soft-cost lay, then blocker lifts up to set 3) for +BATT, NRF_CSN, NRF_SCK in turn,
each on the board the previous one left (whole board); r=5. usage: python3 scripts/e419_whole.py <wi> -> runs/builder/e419/whole_w<wi>.json"""
import sys, json, time, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
wi = sys.argv[1]
src = (ROOT / "scripts/e419_lift3.py").read_text().split("plan = [")[0]
G = {"__name__": "x", "__file__": str(ROOT / "scripts/e419_lift3.py")}
sys.argv = ["x", wi]
exec(src, G)
A, inp, g, F, R3, bk, NETS, pcbnew, near, Fin3, MF, ids, objs, D = (G[k] for k in
    ("A", "inp", "g", "F", "R3", "bk", "NETS", "pcbnew", "near", "Fin3", "MF", "ids", "objs", "D"))
Fin, lift_local, lay_all, finish, old_copper = G["Fin"], G["lift_local"], G["lay_all"], G["finish"], G["old_copper"]
R = 5
plan = [("+BATT", ["GND"]), ("NRF_CSN", ["CHUK_P_GND"]), ("NRF_SCK", ["NRF_IRQ"])]
cur = Path(g["BASE"])
untouched = cur


def opens(b):
    r = A.autopsy(str(b), str(inp))
    return r, sorted(o["net"] for o in r["list"])


def drc(b):
    dd = F.drc(b)
    nd = F.vdelta(F.vkeys(dd), bk)
    nd.pop("track_dangling|Track", 0)
    return nd, sum(R3.open_by_net(dd).values())


r0, o0 = opens(untouched)
d0 = drc(untouched)
out = dict(untouched_opens=len(o0), untouched_kicad_missing=d0[1], steps=[])
for net, lift in plan:
    row = dict(net=net, lift=lift)
    t0 = time.time()
    o_net = objs.get(net)
    if not o_net:
        row["skip"] = "no open connection"
        out["steps"].append(row)
        continue
    try:
        g["BASE"] = cur
        line = (o_net["a"], o_net["b"])
        lifted = set(lift)
        tag = "e419W_w%s_%s" % (wi, net)
        dst, n = g["make"](tag, lifted, line, R)
        r1 = A.autopsy(str(dst), str(inp))
        todo = [o for o in r1["list"] if o["net"] == net or o["net"] in lifted]
        Fn = Fin3(str(dst), str(inp))
        Fn.cost_segs = old_copper(Fn, lifted, line, R)
        laid = []
        lay_all(Fn, ids, [o for o in todo if o["net"] == net],
                sorted([o for o in todo if o["net"] != net], key=lambda o: -o["length"]), laid, row, "A_")
        nxt = D / (tag + "_A.kicad_pcb")
        finish(dst, nxt, laid, row, "A_")
        stage = nxt
        row["rungs"] = [dict(set=sorted(lifted), stuck=row["A_stuck_laid"], back="%d/%d" % (row["A_back"], row["A_back_total"]))]
        for rnd in range(2):
            rr = A.autopsy(str(stage), str(inp))
            fails = [o for o in rr["list"] if o["net"] in lifted]
            if not fails or len(lifted) >= 3:
                break
            o = max(fails, key=lambda o: o["length"])
            fl = (o["a"], o["b"])
            bd = pcbnew.LoadBoard(str(stage))
            cands = {}
            for t in bd.GetTracks():
                nm = t.GetNetname()
                if nm and nm not in NETS and nm not in lifted and near(t, fl[0], fl[1], R + 1):
                    cands[nm] = cands.get(nm, 0) + 1
            found = None
            for c in sorted(cands, key=lambda c: -cands[c])[:8]:
                d1, _ = lift_local(stage, "e419Wt_w%s" % wi, {c}, fl, R + 1)
                if Fin(str(d1), str(inp)).lay(o):
                    found = c
                    break
            if not found:
                row["rungs"].append(dict(blocker=None))
                break
            lifted.add(found)
            dst2, _ = lift_local(stage, "e419W_w%s_%s_k%d" % (wi, net, rnd), {found}, fl, R + 1)
            r2 = A.autopsy(str(dst2), str(inp))
            relay = sorted([o for o in r2["list"] if o["net"] in lifted], key=lambda o: -o["length"])
            Fn = Fin3(str(dst2), str(inp))
            laid = []
            rw = {}
            lay_all(Fn, ids, [], relay, laid, rw, "B_")
            stage2 = D / ("e419W_w%s_%s_B%d.kicad_pcb" % (wi, net, rnd))
            finish(dst2, stage2, laid, rw, "B_")
            row["rungs"].append(dict(set=sorted(lifted), blocker=found, back="%d/%d" % (rw["B_back"], rw["B_back_total"])))
            stage = stage2
        row["set_size"] = len(lifted)
        final = D / ("e419W_w%s_after_%s.kicad_pcb" % (wi, net))
        shutil.copy(stage, final)
        for ext in (".kicad_pro", ".kicad_dru"):
            if stage.with_suffix(ext).exists():
                shutil.copy(stage.with_suffix(ext), final.with_suffix(ext))
        cur = final
        row["wall_s"] = round(time.time() - t0, 1)
        rr, on = opens(cur)
        nd, km = drc(cur)
        row.update(opens_after=len(on), closed=(net not in on), new_drc=nd, kicad_missing=km)
        row["opens_by_net_delta"] = {n: on.count(n) - o0.count(n) for n in set(on) | set(o0) if on.count(n) != o0.count(n)}
    except Exception as e:  # noqa
        import traceback
        traceback.print_exc()
        row["error"] = repr(e)[:200]
    out["steps"].append(row)
    print(json.dumps({k: v for k, v in row.items() if not k.startswith(("A_", "B_"))}, default=str), flush=True)
    json.dump(out, open(D / ("whole_w%s.json" % wi), "w"), indent=1, default=str)
