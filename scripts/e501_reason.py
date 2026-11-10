"""E501 s2 part 3: per via-cause open left on Aleste c1 (after finisher v2): reason.
no_path_grid = no path at fine grid, cap not hit; cap = A* hit MAX_EXPAND; drc_reject:<rule> = path found, laid alone, KiCad DRC flags it.
Writes runs/builder/e501/s2/reasons_c1.json; prints the counts."""
import collections, inspect, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import router.learn.viaspot.maze_finisher as MF  # noqa: E402
from router.finish import own_finisher as OF  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402

# instrumented astar: sets MF.CAPPED when the expansion cap ends the search
src = inspect.getsource(MF.astar).replace("if n > MAX_EXPAND:\n            return None", "if n > MAX_EXPAND:\n            CAPPED[0] = True\n            return None")
MF.CAPPED = [False]
exec(src, MF.__dict__)

W = ROOT / "runs/builder/e501/s2/c1"
w = [p for p in W.iterdir() if p.is_dir() and "Aleste" in p.name][0]
final, inp = w / "final.kicad_pcb", w / "input.kicad_pcb"
ids_txt = final.read_text()
import re  # noqa: E402
ids = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', ids_txt, re.M)}
opens = [o for o in OF._opens(final, inp) if o["class"] == "via"]
before0, _, bt0 = last_pass._score(final, inp)
MF.MAX_EXPAND, MF.MARGINS, MF.FINE = 3000000, (8.0, 20.0, 40.0), True
F = MF.Finisher(final, inp)
rows = []
t0 = time.time()
for i, o in enumerate(opens):
    row = {"net": o["net"], "len": o["length"]}
    MF.CAPPED[0] = False
    try:
        r = F.lay(o, None)
    except Exception as e:  # noqa: BLE001
        r, row["err"] = None, str(e)[:60]
    if not r:
        row["reason"] = "cap" if MF.CAPPED[0] else "no_path_grid"
    else:
        ls, uu = MF.lines_for(F, ids, o["net"], r)
        cand = w / "one.kicad_pcb"
        MF.write(final, cand, [ls])
        after, report, bt1 = last_pass._score(cand, inp)
        bad = MF.bad_uuids(report)
        mine = sorted({t for u, t in bad.items() if u in uu})
        newt = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
        if mine or after[0] > before0[0] or after[2] > before0[2] or newt:
            row["reason"] = "drc_reject:" + ",".join(mine or newt or ["count"])
        else:
            row["reason"] = "ok_alone"
    rows.append(row)
cnt = collections.Counter(r["reason"] for r in rows)
(W.parent / "reasons_c1.json").write_text(json.dumps({"n": len(rows), "counts": cnt, "rows": rows, "s": round(time.time() - t0)}, indent=1))
print(json.dumps({"n": len(rows), "counts": cnt, "s": round(time.time() - t0)}))
