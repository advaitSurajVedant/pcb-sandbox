"""E222: replay only the pour stage from a pre-pour snapshot, with per-call timing.
usage: e222_replay.py <pre-pour snapshot> <input board> <outdir>   (env E222_OFF=1 -> old path)"""
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.fr_keepout import pour  # noqa: E402

snap, inp, outdir = map(Path, sys.argv[1:4])
outdir.mkdir(parents=True, exist_ok=True)
out = outdir / "routed.kicad_pcb"
shutil.copyfile(snap, out)
for ext in (".kicad_pro", ".kicad_dru"):
    if inp.with_suffix(ext).exists():
        shutil.copyfile(inp.with_suffix(ext), out.with_suffix(ext))
t = time.monotonic()
info = pour.power_pour(out, inp, t + 1e9)
info["pour_s"] = round(time.monotonic() - t, 1)
info["timing"] = pour.TIMES if hasattr(pour, "TIMES") else {}
(outdir / "info.json").write_text(json.dumps(info))
print(json.dumps({k: info[k] for k in ("before", "after", "kept", "tried", "pour_s", "timing")}))
