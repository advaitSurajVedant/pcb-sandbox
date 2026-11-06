"""E401 step 2: sort the new shorting/crossing/clearance items of the lifted re-route by whose copper they hit.
/usr/bin/python3 scripts/e401_sort.py  -> runs/builder/e401/s3.json (details), prints one summary line per window.
Uses the last run's boards under runs/builder/e401/lift/work/<short>/w<i>/ (lifted, clip, out)."""
import json, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import section_route3 as R3  # noqa
import pcbnew  # noqa
from router.bundle_finish import finish as F  # noqa
mm = pcbnew.ToMM
BAND, OUTSET = 2.0, 1.5
LIFT = Path("runs/builder/e401/lift")
TYPES = ("shorting_items", "tracks_crossing", "clearance", "hole_clearance", "copper_edge_clearance")


def ext(t):
    if t.GetClass() == "PCB_TRACK":
        a, b = t.GetStart(), t.GetEnd()
        return [(mm(a.x), mm(a.y)), (mm(b.x), mm(b.y))]
    p = t.GetPosition()
    return [(mm(p.x), mm(p.y))]


def inside(pts, C):
    return all(C[0] - .01 <= x <= C[2] + .01 and C[1] - .01 <= y <= C[3] + .01 for x, y in pts)


def main():
    out = {}
    for short in ["Aleste", "karabas-nano", "Nunchuk", "PSLab"]:
        base_b = R3.OUT / "s4work" / short / "base.kicad_pcb"
        bb = pcbnew.LoadBoard(str(base_b))
        bd = F.drc(base_b)
        old = {(v["type"], round(v["items"][0]["pos"]["x"], 1), round(v["items"][0]["pos"]["y"], 1))
               for v in bd["violations"] if v.get("items") and v["items"][0].get("pos")}
        for wi in range(3):
            row = json.load(open(LIFT / (short + "_w" + str(wi) + ".json")))[0]
            w = LIFT / "work" / short / ("w" + str(wi))
            wb = R3.shrink_box(bb, row["win"])
            B = [wb[0] - BAND, wb[1] - BAND, wb[2] + BAND, wb[3] + BAND]
            C = [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET]
            lb = pcbnew.LoadBoard(str(w / "lifted.kicad_pcb"))
            ob = pcbnew.LoadBoard(str(w / "out.kicad_pcb"))
            routed = set(json.load(open(w / "routed.json")))
            lu = {t.m_Uuid.AsString() for t in lb.GetTracks()}
            ou = {t.m_Uuid.AsString(): t for t in ob.GetTracks()}
            dd = F.drc(w / "out.kicad_pcb")
            cnt = collections.Counter()
            for v in dd["violations"]:
                if v["type"] not in TYPES or not v.get("items") or not v["items"][0].get("pos"):
                    continue
                if (v["type"], round(v["items"][0]["pos"]["x"], 1), round(v["items"][0]["pos"]["y"], 1)) in old:
                    continue
                kinds = []
                for it in v["items"]:
                    u = it.get("uuid")
                    t = ou.get(u)
                    if t is not None:
                        ins = inside(ext(t), C)
                        if u in lu:
                            kinds.append(("keptIN" if ins else "keptOUT") + ("*" if t.GetNetname() in routed else ""))
                        else:
                            kinds.append("new" if ins else "newOUT")
                    else:
                        p = it.get("pos") or {}
                        kinds.append("padzone" + ("IN" if inside([(p.get("x", 0), p.get("y", 0))], C) else "OUT"))
                k = "+".join(sorted(kinds))
                if any(x.startswith("kept") and x.endswith("*") for x in kinds) and "new" in kinds:
                    c = "S"
                elif "newOUT" in kinds:
                    c = "D"
                elif "new" in kinds and any(x.startswith("keptOUT") or x == "padzoneOUT" for x in kinds):
                    c = "A"
                elif "new" in kinds and any(x.startswith("keptIN") or x == "padzoneIN" for x in kinds):
                    c = "B"
                elif kinds.count("new") >= 2:
                    c = "E-newnew"
                else:
                    c = "E-other"
                cnt[c] += 1
                cnt["detail:" + k] += 1
            n3 = []
            for brd in (bb, lb, ob):
                n3.append(sum(1 for t in brd.GetTracks() if t.GetNetname() in routed and inside(ext(t), C)))
            out[short + "_w" + str(wi)] = dict(cnt, copper_in_box_base_lifted_out=n3, score=row.get("score"),
                                              left_open=row.get("left_open"), lifted_conn=row.get("lifted_conn"), start=row.get("start"))
            print(short, wi, {k: v for k, v in cnt.items() if not k.startswith("detail")}, n3, row.get("score"), flush=True)
    json.dump(out, open("runs/builder/e401/s3.json", "w"), indent=1)


main()
