"""E570: lay P8000 VCC alone on each v73 t-board, score it, print new DRC types and found/not. Writes runs/builder/e570/drc.json.
usage: uv run python scripts/e570_drc.py"""
import glob, json, os, re, sys
from pathlib import Path
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
from router.finish import own_finisher as OF  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402
MF = OF.MF
res = {}
for r in ("t1", "t2", "t3"):
    d = glob.glob(f"{R}/runs/eval/fr-keepout@v73-e14-{r}/*/*P8000*/s0")[0]
    rt, inp = Path(d) / "routed.kicad_pcb", Path(d) / "input.kicad_pcb"
    before, _, bt0 = last_pass._score(rt, inp)
    opens = OF._opens(rt, inp)
    row = {"opens": [(o["net"], o["width"], round(o["length"], 1)) for o in opens], "before": before}
    for o in opens:
        if o["net"] != "VCC":
            continue
        od = Path(R) / f"runs/builder/e570/{r}-vcc"
        import time
        F = MF.Finisher(rt, inp)
        ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', rt.read_text(), re.M)}
        res_ = F.lay(o, None)
        F.paint(F.idx[o["net"]], res_["w"], res_["segs"], res_["vias"])
        ls, uu = MF.lines_for(F, ids, o["net"], res_)
        od.mkdir(parents=True, exist_ok=True)
        MF.write(rt, od / "raw.kicad_pcb", [ls])
        after, rep, bt1 = last_pass._score(od / "raw.kicad_pcb", inp)
        row["vcc"] = {"w": res_["w"], "segs": len(res_["segs"]), "vias": len(res_["vias"]), "after_with_wire": after,
                      "new_types": {t: n - bt0.get(t, 0) for t, n in bt1.items() if n != bt0.get(t, 0)}}
    res[r] = row
    print(r, json.dumps(row)[:400])
json.dump(res, open(f"{R}/runs/builder/e570/drc.json", "w"), indent=1)
