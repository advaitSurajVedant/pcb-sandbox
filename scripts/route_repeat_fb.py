"""pcb-r6xi PART A step 2: fallback() alone on a copy of a pre_fallback board; prints one JSON line.
usage: route_repeat_fb.py <pre_fallback.kicad_pcb> <input.kicad_pcb (placed)> <workdir>"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

pre, placed, work = (Path(a).resolve() for a in sys.argv[1:4])
work.mkdir(parents=True, exist_ok=True)
out = work / "out.kicad_pcb"
shutil.copyfile(pre, out)
for b in (out, placed):
    pass
shutil.copyfile(pre.with_suffix(".kicad_pro"), out.with_suffix(".kicad_pro"))
UU = re.compile(r"\(uuid [^)]*\)|\(tstamp [^)]*\)")


def norm_sha(p, only_copper=True):
    ls = [UU.sub("", x).strip() for x in Path(p).read_text().splitlines()]
    if only_copper:
        keys = ("(segment", "(via", "(start", "(end", "(width", "(layer", "(net", "(size", "(drill", "(at")
        ls = [x for x in ls if x.startswith(keys)]
    return hashlib.sha256("\n".join(sorted(ls)).encode()).hexdigest()[:12], len(ls)


rec = {"paths": [], "drc": []}
_run = subprocess.run


def run(cmd, *a, **k):
    r = _run(cmd, *a, **k)
    if isinstance(cmd, list) and len(cmd) > 2 and "gridroute" in Path(str(cmd[1])).name:
        try:
            j = json.loads([ln for ln in r.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception:
            j = {}
        h = norm_sha(cmd[3])[0] if Path(cmd[3]).exists() else None
        j.pop("s", None)
        rec["paths"].append({"net": cmd[4], "ua": cmd[5], "ub": cmd[6], "res": j, "dst_copper_sha": h})
    return r


subprocess.run = run
_drc = drc.run


def drun(path, *a, **k):
    r = _drc(path, *a, **k)
    rep = r.get("report") or {}
    items = []
    for key in ("violations", "unconnected_items", "schematic_parity"):
        for v in rep.get(key) or []:
            items.append((key[:5], v.get("type"), tuple(sorted((i.get("description") or "")[:60] for i in v.get("items") or []))))
    if "unc0" not in rec:
        rec["unc0"] = [[(i.get("uuid"), i.get("description")) for i in v.get("items") or []] for v in rep.get("unconnected_items") or []]
    rec["drc"].append({"shorts": r.get("shorts"), "errors": r.get("errors"), "unconnected": r.get("unconnected"),
                       "n": len(items), "sha": hashlib.sha256(repr(sorted(items)).encode()).hexdigest()[:12],
                       "items": sorted(items)})
    return r


drc.run = drun
import os
if os.environ.get("FB_ISLAND"):
    fallback.GRIDROUTE = ROOT / "scripts/gridroute_island.py"
t = time.monotonic()
info = fallback.fallback(out, placed, time.monotonic() + 240)
rec["info"] = {k: info.get(k) for k in ("tried", "added", "routed_fail", "before", "after", "batches", "unconnected")}
rec["pre_sha"] = hashlib.sha256(pre.read_bytes()).hexdigest()[:12]
rec["s"] = round(time.monotonic() - t, 1)
# reduce the DRC item lists to what differs from the first call (the baseline)
base = set(map(tuple, [(a, b, tuple(c)) for a, b, c in rec["drc"][0]["items"]])) if rec["drc"] else set()
for d in rec["drc"]:
    d["new"] = [list(x) for x in d.pop("items") if tuple(x) not in base][:6]
Path(work / "rec.json").write_text(json.dumps(rec, indent=1, default=list))
print(json.dumps({"pre": rec["pre_sha"], "added": info.get("added"), "paths": [(p["net"], p["res"].get("ok"), p["dst_copper_sha"]) for p in rec["paths"]],
                  "drc": [(d["shorts"], d["errors"], d["unconnected"], d["sha"]) for d in rec["drc"]], "after": info.get("after"), "s": rec["s"]}))
