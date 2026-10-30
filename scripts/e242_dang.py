"""List dangling DRC items of a board: python scripts/e242_dang.py <board> <input>"""
import sys
sys.path.insert(0, ".")
from pathlib import Path
from router.fr_keepout import last_pass
sc, rep, bt = last_pass._score(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
print(bt)
n = 0
for k in ("violations",):
    for v in rep.get(k, []):
        if "dangling" in v.get("type", ""):
            n += 1
            if n <= 8:
                print(v["type"], [(i.get("description", "")[:40], i.get("pos")) for i in v.get("items", [])])
