"""pcb-6nsn items 3-4: write boards.tsv, the class column of table.tsv and README.md (stored files; informational)."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "runs/builder/near-clean"
g = json.load(open(OUT / "geom.json"))
rows = [l.rstrip("\n").split("\t") for l in open(OUT / "table.tsv")]
hdr, body = rows[0], rows[1:]
refisl = json.load(open(OUT / "refisl.json"))  # stored reference routes: islands of the net (pcbnew), where no DRC json
for r in body:
    for i, run in ((11, "r1"), (12, "r2")):
        k = "%s|%s|%s" % (r[0], run, r[2])
        if k in refisl:
            r[i] = "REF-OPEN" if len(refisl[k]) > 1 else "REF-CLOSED"
        else:
            r[i] = "NOT READ"

# row class (geometry from geom.json; ref from table.tsv columns ref_r1/ref_r2; stage FR-UNROUTED everywhere)
BOXED = {("shutter_Shutter_V4", "CON1.3")}  # 0 open rays on both layers, FIXED part


def row_class(r):
    b, net, ref = r[0], r[2], r[11]
    if ref == "REF-OPEN" or r[12] == "REF-OPEN":
        return "BOARD-BOUND(REF-OPEN)"
    pads = [k for k in g[b]["pads"] if k.startswith(net + "|")]
    cr = [c for c in g[b]["cross"] if c["net"] == net and c["dist"] == r[7]]
    crossed = cr[0]["crossed"] if cr else {}
    if b.startswith("fan"):
        return "CHANNEL(straight line crossed on F.Cu and B.Cu; C9.1 leaves by 1 of 24 rays)"
    if len(crossed) >= 2:
        return "CHANNEL?(straight line crossed on %s; detour unread) -> UNKNOWN" % ",".join(sorted(crossed))
    if crossed:
        return "UNKNOWN(pads leave; straight line crossed on %s only)" % ",".join(sorted(crossed))
    return "UNKNOWN(pads leave; nothing crosses the straight line)"


hdr2 = hdr + ["class"]
with open(OUT / "table.tsv", "w") as f:
    f.write("\t".join(hdr2) + "\n")
    for r in body:
        r = r[:15]
        f.write("\t".join(r + [row_class(r)]) + "\n")

boards = {
    "DasBlinkinput_Das_Blinkinput": ("MIXED", "C501-Pad1 REF-OPEN (BOARD-BOUND); C501-Pad2 REF-CLOSED, pads leave, F.Cu line crossed by VGND (UNKNOWN)", 0),
    "NavigationThing_NavigationThing": ("UNKNOWN", "4 rows FR-UNROUTED, REF-CLOSED, pads leave, 3 of 4 straight lines uncrossed; routed_drc has 6 errors besides opens (cannot be PLACER-CAUSE by definition)", 6),
    "ThinkerShield_ThinkerShield": ("UNKNOWN", "3 rows FR-UNROUTED, REF-CLOSED, pads leave; 2 errors besides opens", 2),
    "bee-light-measurement-matrix_bee-light-measurement-matrix": ("UNKNOWN", "open in r2 only: r1's fallback closed it (route noise); pads leave (9-15 rays)", 0),
    "clock_cb2": ("UNKNOWN", "R7.2 to U3.1 FR-UNROUTED, REF-CLOSED, pads leave, B.Cu line crossed by 4 PROG nets; 15 errors besides opens", 15),
    "fan_controller_fan_controller": ("NEEDS-ROUTE", "C9.1 leaves by 1 of 24 rays (B.Cu; blockers C4,C5,R4,R1 all FREE), the 3.6 mm line to the +5V track is crossed on both layers (+12V, ~MCLR / SW(CN7)); one route of the board with C9 pad 1's neighbours moved would settle it", 0),
    "shutter_Shutter_V4": ("BOARD-BOUND", "/SCK REF-OPEN in both reference runs; CON1.3 (FIXED) has 0 open rays", 0),
}
with open(OUT / "boards.tsv", "w") as f:
    f.write("board\tclass\tn_open_r1\tn_open_r2\terrors_besides_open\treason\n")
    rec = {x["board"]: x for x in json.load(open(OUT / "recount.json"))}
    for b, (c, why, e) in boards.items():
        x = rec[b]
        f.write("\t".join([b, c, str(x["r1"]["open"]), str(x["r2"]["open"]), str(e), why]) + "\n")
cnt = {}
for c, _, _ in boards.values():
    cnt[c] = cnt.get(c, 0) + 1
print(cnt)
