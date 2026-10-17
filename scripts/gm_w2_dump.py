"""Run under /usr/bin/python3 (pcbnew). argv: input_board routed_board out.json. Dumps predicted bundles (router's own
compute) and the routed board's tracks/vias/rules."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pcbnew  # noqa: E402
from router.fr_keepout import bundles  # noqa: E402
d = bundles.compute(sys.argv[1])
b = pcbnew.LoadBoard(sys.argv[2])
NM = 1e6
tr, vi = [], []
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        vi.append([t.GetPosition().x / NM, t.GetPosition().y / NM, t.GetWidth(pcbnew.F_Cu) / NM, t.GetNetname()])
    else:
        s, e = t.GetStart(), t.GetEnd()
        tr.append([b.GetLayerName(t.GetLayer()), s.x / NM, s.y / NM, e.x / NM, e.y / NM, t.GetWidth() / NM, t.GetNetname()])
ds = b.GetDesignSettings()
out = {"bundles": d["bundles"], "tracks": tr, "vias": vi, "min_clear": ds.m_MinClearance / NM,
       "min_track": ds.m_TrackMinWidth / NM}
Path(sys.argv[3]).write_text(json.dumps(out))
print("ok", len(tr), len(vi), len(d["bundles"]), out["min_clear"], out["min_track"])
