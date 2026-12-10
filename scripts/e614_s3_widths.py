"""E614 step 3, part 1: stored width / net-class clearance per net vs the harness (default class copied). No Freerouting."""
import collections
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.append("/usr/lib/python3/dist-packages")
import pcbnew  # noqa: E402
import e611_legs as E  # noqa: E402

out = []
for name, r, i, d in E.boards():
    sub = next((s for s in ("P8000", "srambo", "tiny-8088") if s in name), None)
    rows = Path("runs/e614/rows_" + sub + ".jsonl") if sub else None
    if not rows or not rows.exists():
        continue
    b = pcbnew.LoadBoard(str(r))
    ds = b.GetDesignSettings()
    dflt = ds.m_NetSettings.GetDefaultNetclass()
    dw, dc = dflt.GetTrackWidth(), dflt.GetClearance()
    for line in rows.read_text().splitlines():
        row = json.loads(line)
        net = row["net"]
        ni = b.FindNet(net)
        ws = sorted({t.GetWidth() for t in b.GetTracks() if t.GetNetname() == net and t.GetClass() != "PCB_VIA"})
        cl = ds.m_NetSettings.GetEffectiveNetClass(net)
        cw = cl.GetTrackWidth() if cl else None
        cc = cl.GetClearance() if cl else None
        cname = cl.GetName() if cl else None
        wm = any(w != dw for w in ws)
        cm = bool(cw is not None and (cw != dw or cc != dc))
        out.append({"board": sub, "net": net, "found": row["found"], "kind": row.get("kind"),
                    "stored_w": [w / 1e6 for w in ws], "harness_w": dw / 1e6, "class": cname,
                    "class_w": None if cw is None else cw / 1e6, "class_clr": None if cc is None else cc / 1e6,
                    "harness_clr": dc / 1e6, "width_mismatch": wm, "class_mismatch": cm, "mismatch": wm or cm})
Path("runs/e614/step3_widths.json").write_text(json.dumps(out, indent=0))
print(len(out), dict(collections.Counter((o["found"], o["mismatch"]) for o in out)))
print(dict(collections.Counter((o["found"], o["width_mismatch"], o["class_mismatch"]) for o in out)))
print(dict(collections.Counter(o["class"] for o in out)))
