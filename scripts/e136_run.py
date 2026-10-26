"""E136 s1: plan stage alone. usage (system python): e136_run.py <PSLab|karabas> [--nodrc]. Output runs/builder/e136/<short>/"""
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
NAMES = {"PSLab": "pcbench__kitspace_PSLab", "karabas": "pcbench__karabas-nano_karabas-nano-revB"}
for a in sys.argv[2:]:   # KEY=VALUE arguments become environment variables (E136_LIMIT=40 E136_TAG=_t ...)
    if ":" in a:   # KEY:VALUE, e.g. E136_LIMIT:40
        os.environ[a.split(":")[0]] = a.split(":", 1)[1]
short = sys.argv[1]
bid = NAMES[short]
from router.bundle_finish import finish as F  # noqa: E402
from router.fr_keepout import e136, plan_input  # noqa: E402

tag = os.environ.get("E136_TAG", "")
out = "runs/builder/e136/%s%s" % (short, tag)
os.makedirs(out, exist_ok=True)
inp = "data/boards/%s/input.kicad_pcb" % bid
dst = out + "/plan.kicad_pcb"
shutil.copyfile(inp, dst)
F._sidecars(inp, dst)
st = e136.plan(inp, dst, plan_input.required_path(bid))
if "--nodrc" not in sys.argv:
    t = time.time()
    base = F.drc(inp)
    new = F.drc(dst)
    st["drc_new"] = F.vdelta(F.vkeys(new), F.vkeys(base))
    st["shorts"] = F.counts(new)[0].get("shorting_items", 0) - F.counts(base)[0].get("shorting_items", 0)
    st["drc_s"] = round(time.time() - t)
json.dump(st, open(out + "/s1.json", "w"), indent=1)
print(json.dumps(st)[:1500])
