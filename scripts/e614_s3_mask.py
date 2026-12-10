"""E614 step 3 part 6: solder_mask_bridge marks on the stored P8000 board (input DRC of the stored copper)."""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.append("/usr/lib/python3/dist-packages")
import e611_legs as E  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402

nets = {json.loads(l)["net"] for l in open("runs/e614/own_P8000.jsonl")}
for name, r, i, d in E.boards():
    if "P8000" not in name:
        continue
    dd = F.drc(r)
    keys = {"%s|%s" % (k[0], "+".join(k[1])): n for k, n in F.vkeys(dd).items() if "mask" in k[0]}
    tot = on = 0
    ex = None
    for v in dd["violations"]:
        if v["type"] != "solder_mask_bridge":
            continue
        ds = [(it.get("description") or "") for it in v.get("items") or []]
        ex = ex or ds
        if sorted(x.split(" ")[0] for x in ds) != ["PTH", "Track"]:
            continue
        tot += 1
        tr = next(x for x in ds if x.startswith("Track"))
        m = re.search(r"\[([^\]]*)\]", tr)
        on += bool(m and m.group(1) in nets)
    res = {"mask_keys": keys, "pth_track_total": tot, "pth_track_on_20_nets": on, "example": ex}
    Path("runs/e614/step3_mask.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res)[:600])
