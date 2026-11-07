"""E404: FR start counts. usage: e404_run.py <short> -> runs/builder/e404/<short>/{des,raw,snap}/k<i>/ ; json to res.json.
Variants: des = raw ExportSpecctraDSN of designer board; raw = same of our v63 board; snap = ours + pad snap (10 um).
Each 3 runs (30 s cap) for the start count; plus one 3 s run per variant for the unrouted list ('list')."""
import json, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import window_clip as W  # noqa
import section_route3 as R3  # noqa
import pcbnew  # noqa
from router.bundle_finish import finish as F  # noqa
from router.fr_keepout.snap_ends import snap_dsn  # noqa

short = sys.argv[1]
name = R3.BOARDS[short]
root = R3.ROOT / "runs/builder/e404" / short
root.mkdir(parents=True, exist_ok=True)
ours = R3.ROOT / "runs/builder/e402" / short / "r1" / "board.kicad_pcb"
des = R3.ROOT / "runs/fixtures" / name[len("pcbench__"):] / "raw.kicad_pcb"
texts, ku = {}, {}
for v, src in (("des", des), ("raw", ours)):
    d = root / v
    d.mkdir(exist_ok=True)
    cb = d / "board.kicad_pcb"
    shutil.copyfile(src, cb)
    try:
        F._sidecars(src, cb)
    except Exception as e:  # noqa
        print("sidecars", v, e)
    ku[v] = len(F.opens(F.drc(cb)))
    b = pcbnew.LoadBoard(str(cb))
    pcbnew.ExportSpecctraDSN(b, str(d / "e.dsn"))
    texts[v] = (d / "e.dsn").read_text()
ku["snap"] = ku["raw"]
(root / "snap").mkdir(exist_ok=True)
texts["snap"] = snap_dsn(texts["raw"], 10.0)[0]


def one(job):
    v, k, cap = job
    d = root / v / k
    d.mkdir(parents=True, exist_ok=True)
    (d / "c.dsn").write_text(texts[v])
    W.fr(d / "c.dsn", d, cap)
    log = (d / "fr.log").read_text()
    m = re.search(r"stage started on board \S+ for (\d+) unrouted", log)
    return v, k, int(m.group(1)) if m else None


jobs = [(v, f"k{i}", 30) for v in texts for i in range(3)] + [(v, "list", 3) for v in texts]
res = {"kicad_unrouted": ku, "start": {}}
with ThreadPoolExecutor(6) as ex:
    for v, k, n in ex.map(one, jobs):
        res["start"].setdefault(v, {})[k] = n
(root / "res.json").write_text(json.dumps(res))
print(json.dumps(res))
