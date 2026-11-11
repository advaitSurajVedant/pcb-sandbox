"""60 s gate: do E508 arm B flags write rings into the DSN, PLAIN none? Prints one JSON line."""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e508_launch as L
from router import e335_lay_search as e5
b = L.BOARDS["exg"]
res = {}
for arm in ("plain", "B"):
    wd = ROOT / "runs/builder/e508/dsncheck" / arm
    shutil.rmtree(wd, ignore_errors=True); wd.mkdir(parents=True)
    src, inp = e5.board_paths(b)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    try:
        subprocess.run(L.argv_of(wd, wd / "routed.kicad_pcb", 25, 1), cwd=ROOT, env=L.make_env("exg", arm),
                       stdout=open(wd / "log.txt", "w"), stderr=subprocess.STDOUT, timeout=120)
    except Exception as ex:
        res[arm + "_err"] = str(ex)[:60]
    hits = {}
    for f in wd.rglob("*"):
        if f.is_file() and f.suffix in (".dsn", ".json", ".txt", ".log"):
            t = f.read_text(errors="replace")
            n = t.count("pads_with_local_clearance")
            if n: hits[str(f.relative_to(wd))] = n
    res[arm] = hits
print(json.dumps(res))
