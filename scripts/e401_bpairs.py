"""E401 s3: sample class-B DRC items (Nunchuk w1) with the rule text KiCad gives (actual vs required clearance)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import section_route3 as R3  # noqa
from router.bundle_finish import finish as F  # noqa
base = F.drc(R3.OUT / "s4work" / "Nunchuk" / "base.kicad_pcb")
old = {(v["type"], round(v["items"][0]["pos"]["x"], 1), round(v["items"][0]["pos"]["y"], 1)) for v in base["violations"] if v.get("items") and v["items"][0].get("pos")}
n = 0
for w in (1, 2):
    dd = F.drc(Path(f"runs/builder/e401/lift/work/Nunchuk/w{w}/out.kicad_pcb"))
    for v in dd["violations"]:
        it = v.get("items") or []
        if not it or not it[0].get("pos") or v["type"] == "track_dangling":
            continue
        if (v["type"], round(it[0]["pos"]["x"], 1), round(it[0]["pos"]["y"], 1)) in old:
            continue
        if n < 10:
            print(w, v["type"], v.get("description", "")[:110], "|", " ; ".join(i.get("description", "")[:60] for i in it))
        n += 1
