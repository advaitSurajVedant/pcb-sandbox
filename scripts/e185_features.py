"""E185: board features for the via-cost trainer -> runs/builder/e185/features.json (25 boards)."""
import importlib.util
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path.home() / "pcb-data/pcbench"
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
TARGETS = ["kitspace_PSLab", "kitspace_120-channel-test-board", "Aleste-520EX_aleste"]


def normalize(text):
    """Boards that name copper layers 'F.Cu-L1', 'L2.PWR': give them the standard names so the parser sees them."""
    ren = {}
    for m in re.finditer(r"\(\s*(\d+)\s+(\"[^\"]+\"|\S+)\s+(signal|power|mixed|jumper)", text):
        n, nm = int(m.group(1)), m.group(2)
        if n <= 31 and not nm.strip('"').endswith(".Cu"):
            ren[nm] = "F.Cu" if n == 0 else "B.Cu" if n == 31 else "In%d.Cu" % n
    for old, new in ren.items():
        text = text.replace(old, new)
    return text


def feats(name):
    p = DATA / name / "unrouted.kicad_pcb"
    b = A.parse_board(p, text=normalize(p.read_text(errors="replace")))
    segs = A.ratsnest(b, max_pads=5000)
    n = len(segs)
    cr = A.crossings(segs, 20.0)
    x0, y0, x1, y1 = b["bbox"]
    area_cm2 = max(1e-6, (x1 - x0) * (y1 - y0) / 100.0)
    pads = [q for q in b["pads"] if q[7]]
    pitch = None
    for i, a in enumerate(pads):
        for c in pads[i + 1:]:
            if abs(a[0] - c[0]) < 5 and abs(a[1] - c[1]) < 5 and a[7] != c[7]:
                d = math.hypot(a[0] - c[0], a[1] - c[1])
                if d > 0.05 and (pitch is None or d < pitch):
                    pitch = d
    pairs = cr.get("crossing_pairs")
    return {"connections": n,
            "crossings_per_conn": (pairs / n if pairs is not None and n else None),
            "layers": len(b["layers"]), "plane_layers": len(A._planes(b)),
            "density": n / area_cm2, "min_pad_pitch": pitch,
            "crossings_partial": bool(cr.get("partial"))}


if __name__ == "__main__":
    plan = json.load(open(ROOT / "runs/builder/e185/plan.json"))
    names = [r[0] for r in plan] + TARGETS
    out = {}
    for nm in names:
        try:
            out[nm] = feats(nm)
        except Exception as e:
            out[nm] = {"error": repr(e)}
    (ROOT / "runs/builder/e185/features.json").write_text(json.dumps(out, indent=1))
    miss = {k: [f for f, v in d.items() if v is None] or d.get("error") for k, d in out.items()}
    print(json.dumps({k: v for k, v in miss.items() if v}))
    tr = [out[r[0]]["connections"] for r in plan if "connections" in out[r[0]]]
    print("train conns", min(tr), max(tr), "targets", {t: out[t].get("connections") for t in TARGETS})
