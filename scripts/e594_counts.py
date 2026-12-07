"""E594: candidate counts per board -> runs/e594/counts.md. 'pre-P0' = big parts inside the outline and clear of each
other (box extents, clearance 0.3 mm) and of the board's fixed parts' pad extents; the real P0 check needs the placer
fill (next step, machine)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e589_launch as L  # noqa: E402
from router.place import bigfirst_any as G  # noqa: E402
from router.place import pcb_ops  # noqa: E402
from router.place.bigfirst import dims  # noqa: E402

BOARDS = ["cb2", "ice", "nav", "vga", "avr", "bobc"]
CLR = 0.3


def rect(ch, ref, pose):
    b = G.rbox(ch, ref, pose[2])
    return pose[0] + b[0], pose[1] + b[1], pose[0] + b[2], pose[1] + b[3]


def hit(a, b, m=CLR):
    return a[0] < b[2] + m and b[0] < a[2] + m and a[1] < b[3] + m and b[1] < a[3] + m


def pre_p0(d, ch, poses):
    x0, y0, x1, y1 = G.area_box(d)
    rs = {r: rect(ch, r, p) for r, p in poses.items()}
    if any(a[0] < x0 or a[1] < y0 or a[2] > x1 or a[3] > y1 for a in rs.values()):
        return False
    ks = sorted(rs)
    if any(hit(rs[a], rs[b]) for i, a in enumerate(ks) for b in ks[i + 1:]):
        return False
    for p in d["parts"]:
        if p["free"] or not p["pads"]:
            continue
        xs = [q[1] for q in p["pads"]]
        ys = [q[2] for q in p["pads"]]
        fb = (min(xs) - 0.3, min(ys) - 0.3, max(xs) + 0.3, max(ys) + 0.3)   # pad coords are absolute for fixed parts
        if any(hit(a, fb) for a in rs.values()):
            return False
    return True


lines = ["# E594 candidate counts (generated / distinct pre-P0 ok)", "",
         "| board | big parts | units | generated | pre-P0 ok | mode |", "|---|---|---|---|---|---|"]
for k in BOARDS:
    S = L.V10 / L.BOARDS[k] / "place"
    d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
    ch = G.chain(d)
    ours = None
    fp = ROOT / "runs/e593/arms" / L.BOARDS[k] / "FREE-state0/placed.kicad_pcb"
    if fp.is_file():
        po = L.poses(fp.read_text())
        ours = {r: po[r][:3] for r in ch["big"] if r in po}
    cs = G.candidates_any(d, ours)
    ok = [c for c in cs if pre_p0(d, ch, c["poses"])]
    lines.append("| %s | %d | %d | %d | %d | %s |" % (L.BOARDS[k], len(ch["big"]), len(ch["units"]), len(cs), len(ok),
                                                       cs[0]["params"]["mode"] if cs else "-"))
(ROOT / "runs/e594").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/e594/counts.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
