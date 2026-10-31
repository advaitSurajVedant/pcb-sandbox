"""E294 s1 part B: own finisher on srambo stage-08 (lanes as fixed copper), then lane-keep replay of stage 09 (informational)."""
import json, shutil, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.finish import own_finisher  # noqa: E402
from router.fr_keepout import dangling, legalize, lane_ribbon  # noqa: E402

# reuse lane_mm/drc helpers from e293_replay (source before its replay body)
src_txt = (ROOT / "scripts/e293_replay.py").read_text().split("\nrows = []")[0]
R = {"__file__": str(ROOT / "scripts/e293_replay.py")}
exec(compile(src_txt, "e293_helpers", "exec"), R)
lane_mm, drc, W = R["lane_mm"], R["drc"], R["W"]
O = ROOT / "runs/builder/e294"
O.mkdir(parents=True, exist_ok=True)
R["O"] = O
src = W / "stages/08-fr-ripup.kicad_pcb"
inp = W / "fr-work/input.kicad_pcb"
info = own_finisher.finish(src, inp, O / "fin", rounds=2, budget_s=900)
print(json.dumps({k: info.get(k) for k in ("n_opens", "kept", "opens_after", "new_shorts", "new_drc")}))
j = O / "08j.kicad_pcb"
shutil.copy(info["final"], j)
rows = [("08", lane_mm(src)) + drc(src), ("08j", lane_mm(j)) + drc(j)]
out = O / "replay.kicad_pcb"
shutil.copy(j, out)
legalize.LOCKED.update(lane_ribbon.locked_keys(W / "fr-work"))
dangling.clean(out, inp, inp, time.monotonic() + 540, keep_connected=True, lane_keys=set(legalize.LOCKED))
rows.append(("08j+clean", lane_mm(out)) + drc(out))
t = "\n".join("| %s | %s | %s | %s | %s | %s |" % r for r in rows)
with open(O / "s1.md", "a") as f:
    f.write("\n\nPart B (lane mm, unconnected, shorts, dangling, drc):\n" + t + "\n")
print(t)
