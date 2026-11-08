"""E429: replay the pour guard on v63 run 3's stored boards. For each non-designer pour (runs/builder/e426/pours.json):
board_before = stored board minus that zone; board_after = stored board; guard refuses when other open ends lose a grid path.
usage: python3 scripts/e429_replay.py [board-substring] -> runs/builder/e429/replay.json"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
src = (ROOT / "scripts/e426_remove.py").read_text().split("rows = json.load")[0]
g = {"__file__": str(ROOT / "scripts/e426_remove.py")}
exec(compile(src, "e426_remove", "exec"), g)
from router.fr_keepout import pour
rows = json.load(open(ROOT / "runs/builder/e426/pours.json"))
want = sys.argv[1] if len(sys.argv) > 1 else ""
res = []
for r in rows:
    if r["designer_zone"] or want not in r["board"]:
        continue
    a = json.load(open(g["AD"] / ("pcbench__%s.json" % r["board"])))
    stored = ROOT / a["routed"]
    inp = ROOT / a["input"]
    text, n = g["remove_zone"](stored.read_text(), r["net"], r["layer"])
    tmp = ROOT / ("runs/builder/e429/rm_%d.kicad_pcb" % len(res))
    tmp.write_text(text)
    for ext in (".kicad_pro", ".kicad_dru"):
        s = inp.with_suffix(ext)
        if s.exists():
            tmp.with_suffix(ext).write_text(s.read_text())
    before = pour._paths(tmp, inp)
    after = pour._paths(stored, inp)
    lost = pour.lost_paths(before, after)
    res.append({"board": r["board"][:24], "net": r["net"], "layer": r["layer"], "refused": bool(lost), "ends_walled": len(lost),
                "opens_stored": len(after), "paths_stored": sum(c in pour.GUARD_PATH for c in after.values()),
                "paths_without_pour": sum(c in pour.GUARD_PATH for c in before.values())})
    print(res[-1], flush=True)
    json.dump(res, open(ROOT / "runs/builder/e429/replay.json", "w"), indent=1)
    for f in tmp.parent.glob("rm_*"):
        f.unlink()
