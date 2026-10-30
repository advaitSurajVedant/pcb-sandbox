"""E204 (default off, nothing imports it but its launcher): offer the designer's own vias to the plain router as MOVABLE vias.
build(board, arm, work): reads the scorer's prepared input (runs/structure-freeze/dev-v2-rs2/<board>/input.kicad_pcb), the designer board
(runs/fixtures/<name>/raw.kicad_pcb) and v40's e14-c2 autopsy (opens with class via -> nets). Adds, as ordinary unlocked through vias,
the designer's vias on those nets (arm oracle) or the same count of vias on the same nets each moved to a random legal spot within
5 mm (arm random). A via is a (via ...) item: the DSN writes it as type route, never protect/fix.
usage: python router/fr_keepout/e204_vias.py <board id> <oracle|random> <out dir>   -> <out dir>/input.kicad_pcb + info.json"""
import importlib.util
import json
import math
import random
import re
import shutil
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SFD = ROOT / "runs/structure-freeze/dev-v2-rs2"
AUT = ROOT / "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2"
FIX = {"pcbench__kitspace_PSLab": "kitspace_PSLab", "pcbench__kitspace_120-channel-test-board": "kitspace_120-channel-test-board", "pcbench__Aleste-520EX_aleste": "Aleste-520EX_aleste",
       "pcbench__karabas-nano_karabas-nano-revB": "karabas-nano_karabas-nano-revB"}


def _au():
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def via_nets(bid):
    d = json.loads((AUT / (bid + ".json")).read_text())
    return d, sorted({o["net"] for o in d["list"] if o["class"] == "via"})


def wires_nets(bid):
    """E207: nets of opens with class wires plus every net in their blockers, union of v40 e14 c1 and c2."""
    out = set()
    for r in ("fr-keepout@v40-e14-c1", "fr-keepout@v40-e14-c2"):
        f = ROOT / "runs/autopsy" / r / "dev-v2-rs2" / (bid + ".json")
        if f.exists():
            for o in json.loads(f.read_text())["list"]:
                if o["class"] == "wires":
                    out.add(o["net"])
                    out.update(o.get("blockers") or [])
    return sorted(out)


def designer_vias(bid, au):
    p = ROOT / "runs/fixtures" / FIX[bid] / "raw.kicad_pcb"
    b = au.parse_board(str(p))
    return [(v[0], v[1], v[2], v[3], b["nets"][v[4]]) for v in b["vias"] if v[4] is not None], p


def _rect_dist(px, py, w, h, rot, x, y):
    """Distance from point (x, y) to a pad, by its bounding circle (pad rotation in the parsed rows is not reliable): conservative."""
    return max(0.0, math.hypot(x - px, y - py) - math.hypot(w, h) / 2)


EDGES = []  # E207: Edge.Cuts line segments (x1, y1, x2, y2) of the board, set by build() in wires mode


def _edge_segs(txt):
    out = []
    for m in re.finditer(r"\(gr_line\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)(.*?)\(layer \"Edge.Cuts\"\)", txt, re.S):
        if ")\n\t(gr_" not in m.group(5):
            out.append(tuple(float(m.group(i)) for i in range(1, 5)))
    return out


def _seg_dist(x, y, s):
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - x1 - t * dx, y - y1 - t * dy)


def _legal(x, y, r, net, pads, nets, placed, clr, bbox, edge):
    if any(_seg_dist(x, y, s) < r + edge for s in EDGES):
        return False
    if not (bbox[0] + edge + r <= x <= bbox[2] - edge - r and bbox[1] + edge + r <= y <= bbox[3] - edge - r):
        return False
    for p in pads:
        if nets[p[7]] != net and _rect_dist(p[0], p[1], p[2], p[3], p[4], x, y) < r + clr:
            return False
    return all(math.hypot(px - x, py - y) >= r + pr + clr for px, py, pr in placed)


def _pro_min(path):
    """(min through-hole drill, min via diameter) from the board's .kicad_pro design rules."""
    try:
        r = json.loads(Path(path).read_text())["board"]["design_settings"]["rules"]
        return float(r.get("min_through_hole_diameter", 0)), float(r.get("min_via_diameter", 0))
    except Exception:  # noqa: BLE001
        return 0.0, 0.0


def build(bid, arm, work, seed=0, nets="via"):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    sf = SFD / bid
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (sf / ("input" + ext)).exists():
            shutil.copyfile(sf / ("input" + ext), work / ("plain_input" + ext))
            shutil.copyfile(sf / ("input" + ext), work / ("input" + ext))
    au = _au()
    aut, nets_v = via_nets(bid)
    if nets == "wires":
        nets_v = wires_nets(bid)
    dv, dpath = designer_vias(bid, au)
    offered = [v for v in dv if v[4] in set(nets_v)]
    if arm == "model":  # E228: the model's top spot per via-cause open (runs/builder/e228/use/<board>-model.json), one via per spot
        sj = json.loads((ROOT / "runs/builder/e228/use" / (bid.replace("pcbench__", "") + "-model.json")).read_text())
        offered = [(s_["x"], s_["y"], s_["size"], s_["drill"], s_["net"]) for s_ in sj["sites"]]
    inb = au.parse_board(str(work / "plain_input.kicad_pcb"))
    txt = (work / "plain_input.kicad_pcb").read_text()
    # the file's own net ids: the parsed net list is not indexed by them
    ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}
    clr = max(float(aut["rules"]["clearance"]), 0.25) + 0.02  # the board's hole clearance 0.25 is the larger rule
    mind, minv = _pro_min(work / "input.kicad_pro")
    edge = float(aut["rules"].get("edge_clearance", 0.3)) + (0.2 if nets == "wires" else 0.0)  # E207: margin so no spot breaks the edge rule
    EDGES[:] = _edge_segs(txt) if nets == "wires" else []
    rng = random.Random(seed)
    placed, out, moved, orig = [], [], [], []
    bb = inb["bbox"]
    dropped = 0
    for x, y, sz, dr, net in offered:
        if net not in ids:
            continue
        dr = max(dr, mind)
        sz = max(sz, minv, dr + 0.26)
        nx, ny = x, y
        # same survivors in both arms: the designer's own spot is tested alone against the pads and the earlier survivors' own spots
        if not _legal(x, y, sz / 2, net, inb["pads"], inb["nets"], orig, clr, bb, edge):
            dropped += 1  # it breaks the board's rules against the input pads: not offered
            continue
        orig.append((x, y, sz / 2))
        if arm == "random":
            ok = False
            for _ in range(400):
                a, rr = rng.uniform(0, 2 * math.pi), 5 * math.sqrt(rng.random())
                cx, cy = x + rr * math.cos(a), y + rr * math.sin(a)
                if _legal(cx, cy, sz / 2, net, inb["pads"], inb["nets"], placed, clr, bb, edge):
                    nx, ny, ok = cx, cy, True
                    break
            if not ok:
                dropped += 1
                continue
            moved.append(round(math.hypot(nx - x, ny - y), 2))
        placed.append((nx, ny, sz / 2))
        out.append("\t(via (at %.4f %.4f) (size %s) (drill %s) (layers \"F.Cu\" \"B.Cu\") (net %d) (uuid \"%s\"))\n"
                   % (nx, ny, sz, dr, ids[net], uuid.uuid4()))
    i = txt.rstrip().rfind(")")
    (work / "input.kicad_pcb").write_text(txt[:i].rstrip("\n") + "\n" + "".join(out) + ")\n")
    good = [m for m in moved if m is not None]
    info = dict(board=bid, arm=arm, via_nets=len(nets_v), via_cause_opens=sum(1 for o in aut["list"] if o["class"] == "via"),
                designer_vias_on_nets=len(offered), offered=len(out), designer=str(dpath.relative_to(ROOT)),
                moved_mm_mean=round(sum(good) / len(good), 2) if good else None, dropped_illegal=dropped,
                locked_in_pcb=len(re.findall(r"\(locked", (work / "input.kicad_pcb").read_text())))
    (work / "info.json").write_text(json.dumps(info))
    return info


if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1], sys.argv[2], sys.argv[3])))
