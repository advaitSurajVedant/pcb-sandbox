"""E205 step 1: per copper layer, share of track length horizontal / vertical / diagonal, for the designer's karabas-nano
board and our v40 e14-c2 board; vias per connection. Writes runs/builder/e205/dirs.json, prints one JSON summary.
A segment is horizontal/vertical if within 5 degrees of the axis, else diagonal. usage: python router/escape/e205_dirs.py"""
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGNER = ROOT / "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
OURS = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/routed.kicad_pcb"
AUTOPSY = ROOT / "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json"


def load_autopsy():
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def shares(au, path):
    b = au.parse_board(str(path))
    names = b["layers"]
    acc = {}
    for t in b["tracks"]:
        L = names[t[5]] if t[5] < len(names) else str(t[5])
        dx, dy = abs(t[2] - t[0]), abs(t[3] - t[1])
        ln = math.hypot(dx, dy)
        if ln <= 0:
            continue
        ang = math.degrees(math.atan2(dy, dx))
        k = "h" if ang < 5 else "v" if ang > 85 else "d"
        a = acc.setdefault(L, dict(h=0.0, v=0.0, d=0.0))
        a[k] += ln
    out = {}
    for L, a in acc.items():
        tot = sum(a.values()) or 1
        out[L] = dict(mm=round(tot, 1), **{k: round(a[k] / tot, 3) for k in "hvd"})
    return out, len(b["vias"]), round(sum(v["mm"] for v in out.values()), 1)


def main():
    au = load_autopsy()
    res = {}
    conns = None
    try:
        conns = json.loads(AUTOPSY.read_text()).get("connections")
    except Exception:  # noqa: BLE001
        pass
    for name, p in (("designer", DESIGNER), ("v40_e14_c2", OURS)):
        s, nv, mm = shares(au, p)
        res[name] = dict(layers=s, vias=nv, track_mm=mm, vias_per_connection=round(nv / conns, 3) if conns else None)
    res["connections"] = conns
    res["freerouting_default"] = "top layer horizontal, next vertical (alternating); via cost 50; against-direction cost 2.5"
    d = {L: ("h" if v["h"] >= v["v"] else "v") for L, v in res["designer"]["layers"].items()}
    res["designer_dominant"] = d
    out = ROOT / "runs/builder/e205/dirs.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
