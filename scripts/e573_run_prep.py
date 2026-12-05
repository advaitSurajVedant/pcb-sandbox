"""E573: prep the first 6 of each band (4 + 2 spares), then fill the pick by the integrity rule -> runs/e573/boards.json."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from e573_prep import prep  # noqa: E402
c = json.loads((ROOT / "runs/e573/candidates.json").read_text())
names = []
for b in ("small", "medium", "large"):
    names += [x["name"] for x in c if x["band"] == b][:6]
with ThreadPoolExecutor(3) as ex:
    rows = list(ex.map(prep, names))
pick, replaced, i = [], [], 0
for b in ("small", "medium", "large"):
    got = 0
    for x in [x for x in c if x["band"] == b][:6]:
        r = rows[names.index(x["name"])]
        bad = "err" in r or r["designer_drc"].get("unconnected", 0) > 0.25 * r["budget"]["required"]
        if bad:
            replaced.append(dict(id=r["id"], why=r.get("err") or "designer_open %s of %s" % (r["designer_drc"].get("unconnected"), r["budget"]["required"])))
        elif got < 4:
            got += 1
            pick.append(dict(id=r["id"], band=b, pads=r["pads"], required=r["budget"]["required"], route_s=r["budget"]["route_s"],
                             designer_errors=r["designer_drc"].get("errors"), designer_open=r["designer_drc"].get("unconnected")))
(ROOT / "runs/e573/boards.json").write_text(json.dumps(dict(boards=pick, replaced=replaced), indent=1))
print(json.dumps(dict(n=len(pick), replaced=replaced)))
