"""E434 step 2: replay v63's last-pass step (router/fr_keepout/last_pass.py) on the saved final Aleste board for the 21 via-class
opens only. Per open: gridroute path found?, laid, gate verdict (shorts/errors/unconnected vs best), reason. Local, 20 min cap.
Usage: python3 router/e434_finisher.py  -> runs/builder/e434/b/res.json"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import drc, kicad_py, metrics
from router.fr_keepout import fallback, keepout, reroute

R = Path("runs/eval/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0")
A = Path("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json")
W = Path("runs/builder/e434/b")
CAP = 1200.0
W.mkdir(parents=True, exist_ok=True)
out, cand, inp = (W / "routed.kicad_pcb").resolve(), (W / "cand.kicad_pcb").resolve(), (R / "input.kicad_pcb").resolve()
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    shutil.copy(R / ("routed" + ext), W / ("routed" + ext))
shutil.copy(W / "routed.kicad_pro", W / "cand.kicad_pro")
minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
extra = ["grid-rules", "grid-net-width", "grid-legal"]
t0 = time.monotonic()


def score(p):
    r = drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    bt = {t: (v.get("error", 0) + v.get("errors", 0)) for t, v in (r.get("by_type") or {}).items() if isinstance(v, dict)}
    return reroute.gate_score(r, r["unconnected"]), r["report"], bt


best, rep, bbt = score(out)
print("baseline", best, flush=True)
want = [o for o in json.load(open(A))["list"] if o["class"] == "via"]
if len(sys.argv) > 1:   # test arg: one net name -> its first open only
    want = [o for o in want if o["net"] == sys.argv[1]][:1]
if os.path.exists('runs/builder/e434/rows.txt'):
    _a, _b = map(int, open('runs/builder/e434/rows.txt').read().strip().split(':')); want = want[_a:_b]
conns = fallback.connections_pos(rep)
rows = []
for o in want:
    def d(c):
        return min(abs(c[3][0] - o["a"][0]) + abs(c[3][1] - o["a"][1]) + abs(c[4][0] - o["b"][0]) + abs(c[4][1] - o["b"][1]),
                   abs(c[3][0] - o["b"][0]) + abs(c[3][1] - o["b"][1]) + abs(c[4][0] - o["a"][0]) + abs(c[4][1] - o["a"][1]))
    cs = sorted([c for c in conns if c[0] == o["net"]], key=d)
    row = {"net": o["net"], "a": o["a"], "b": o["b"], "len": o["length"]}
    if not cs or d(cs[0]) > 0.5:
        row["attempted"] = "no"; row["why"] = "not in final DRC unconnected list (matched none)"
        rows.append(row); continue
    if time.monotonic() - t0 > CAP:
        row["attempted"] = "no"; row["why"] = "replay cap"; rows.append(row); continue
    net, ua, ub = cs[0][:3]
    def grid(cap_s, via_cost=None, more=()):
        env = dict(os.environ)
        if via_cost is not None:
            env["GRID_VIA_COST"] = str(via_cost)
        t1 = time.monotonic()
        try:
            p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(out), str(cand), net, ua, ub,
                                str(minima["min_track_width"]), str(minima["min_clearance"]),
                                str(minima.get("min_copper_edge_clearance", 0.3)), str(cap_s)] + extra + list(more),
                               capture_output=True, text=True, timeout=cap_s * 2 + 40, env=env)
            r = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception as e:
            r = {"ok": False, "error": str(e)[:80]}
        r["wall_s"] = round(time.monotonic() - t1, 1)
        return r

    res = grid(40)
    keys = ("ok", "error", "vias", "expanded", "capped", "elapsed", "via_cost", "layers", "grid", "wall_s", "segments")
    row["attempted"] = "yes"; row["path"] = bool(res.get("ok")); row["args"] = extra + ["cap=40", "via_cost=25"]
    row["reason"] = "path" if res.get("ok") else ("cap hit (40 s)" if res.get("capped") else "search exhausted" if res.get("error") == "no path" else res.get("error"))
    row["grid_res"] = {k: v for k, v in res.items() if k in keys}
    if not res.get("ok") and os.environ.get("RELAX", "1") == "1":
        res2 = grid(40, None, ["grid-fine"])   # fine arm: grid-fine (0.05 mm window), cap 40 s, via cost 25
        row["fine"] = {"args": extra + ["grid-fine", "cap=40", "via_cost=25"], **{k: v for k, v in res2.items() if k in keys},
                       "reason": "path" if res2.get("ok") else ("cap hit (40 s)" if res2.get("capped") else "window too big (fell back: none)" if res2.get("error") == "window too big" else "search exhausted" if res2.get("error") == "no path" else res2.get("error"))}
        if res2.get("ok"):
            res = res2; row["path"] = True
    if res.get("ok"):
        kicad_py.run("refill", cand, cand)
        sc, r2, bt = score(cand)
        row["score"] = list(sc)
        row["added"] = {t: n - bbt.get(t, 0) for t, n in bt.items() if n > bbt.get(t, 0)}
        row["laid_kept"] = bool(sc[0] <= best[0] and sc[2] <= best[2] and sc[1] < best[1])
        if row["laid_kept"]:
            cand.replace(out); best, rep, bbt = sc, r2, bt
            conns = fallback.connections_pos(rep)
            shutil.copy(W / "routed.kicad_pro", W / "cand.kicad_pro")
    rows.append(row)
    json.dump({"baseline": list(best), "rows": rows}, open(W / ("res%s.json" % open('runs/builder/e434/rows.txt').read().strip().replace(":", "_")), "w"), indent=1)
    print(o["net"], row.get("path"), row.get("laid_kept"), flush=True)
json.dump({"final": list(best), "rows": rows, "s": round(time.monotonic() - t0)}, open(W / ("res%s.json" % open('runs/builder/e434/rows.txt').read().strip().replace(":", "_")), "w"), indent=1)
print("done", best)
