"""E536 step 2: replay e190 last_pass on stored Aleste v70 t2 board (informational)."""
import importlib.util, json, os, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.sched_setaffinity(0, set(range(12, 24)) | set(range(28, 32)))   # keep off 8-11,24-27 (Referee job)
SRC = Path("runs/eval/fr-keepout@v70-e14-t2/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0")
DST = Path("runs/builder/e536/replay")
DST.mkdir(parents=True, exist_ok=True)
for n in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru", "routed.kicad_pcb", "routed.kicad_pro"):
    if (SRC / n).exists():
        shutil.copyfile(SRC / n, DST / n)
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ap)


def classes(b):
    return ap.autopsy(str(b), str(DST / "input.kicad_pcb"))


from router.fr_keepout import last_pass  # noqa: E402

before = classes(DST / "routed.kicad_pcb")
json.dump(before, open(DST / "autopsy_before.json", "w"), default=str)
t = time.monotonic()
info = last_pass.last_pass(str(DST / "routed.kicad_pcb"), str(DST / "input.kicad_pcb"), t + 1943,
                           extra_args=["grid-rules", "grid-net-width", "grid-legal"])
json.dump(info, open(DST / "e190_info.json", "w"), default=str)
after = classes(DST / "routed.kicad_pcb")
json.dump(after, open(DST / "autopsy_after.json", "w"), default=str)
print(json.dumps({"s": round(time.monotonic() - t), "kept": info.get("kept"), "tried": info.get("tried"),
                  "before": info.get("before"), "after": info.get("after")}))
