"""E595: write runs/e595-repair/{route_plan.json,plan.json,table.md} from rows.json; --dry checks one board's inputs (no routing).
Launch later (not now): tools/gpu-run e595-route uv run python router/e589_launch.py --route --out runs/e595-repair"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REC = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
OUT = ROOT / "runs/e595-repair"
d = json.load(open(OUT / "rows.json"))
R = d["rows"]
ch = [r for r in R if r.get("changed")]
void = [r["board"] for r in ch if r["after"]["contacts"] > 0 or not r["p0_after"]]
lay = []
for r in ch:
    for arm, dr in (("REPAIRED", "runs/e595-repair/out/" + r["board"]), ("RECORD", REC + "/" + r["board"])):
        for k in (1, 2, 3):
            lay.append(dict(board=r["board"], arm=arm, setting="rep%d" % k, dir=dr,
                            p0=r["p0_after"] if arm == "REPAIRED" else r["p0_before"],
                            route=r["board"] not in void))
plan = dict(layouts=lay, note="serial, v74 pin data/e575_pin_v74.json, route_s = record row's, seed 0; RECORD = unrepaired control")
(OUT / "plan.json").write_text(json.dumps(plan, indent=1))
launch = "tools/gpu-run e595-route uv run python router/e589_launch.py --route --out runs/e595-repair"
(OUT / "route_plan.json").write_text(json.dumps(dict(changed=[r["board"] for r in ch], void=void, layouts=len(lay), launch=launch), indent=1))
L = ["# E595 repair-only pass on the record's returned layouts (informational)",
     "Layout = placed.kicad_pcb the record returned (r1; r2 and r3 md5 identical on all boards: %s). Repair = Placer.repair() (the v6 --copper-contact pass) alone, channel-0 margins, grid 0.25; only moved parts written."
     % all(r.get("same_r2_r3") for r in R),
     "Repair pass %s to %s local time (e596 routes on the same machine; repair ran at nice 19). Contacts = KiCad DRC contact-type items (zero-gap = shorting or 0 mm)." % (d["start"], d["end"]), "",
     "| board | changed | parts moved | contacts b/a | zero-gap b/a | DRC all b/a | P0 b/a |", "|---|---|---|---|---|---|---|"]
for r in R:
    if "error" in r:
        L.append("| %s | ERROR %s |" % (r["board"], r["error"]))
        continue
    b, a = r["before"], r["after"]
    L.append("| %s | %s | %s | %d/%d | %d/%d | %d/%d | %s/%s |" % (
        r["board"][:34], "y" if r["changed"] else "n", ",".join(r["moved"]) or "-", b["contacts"], a["contacts"],
        b["zero_gap"], a["zero_gap"], b["drc_all"], a["drc_all"], r["p0_before"], r["p0_after"]))
L += ["", "Summary: %d boards, %d changed (%s)." % (len(R), len(ch), ", ".join(r["board"][:20] for r in ch)),
      "After repair: contacts>0 or P0 fail (VOID) = %s." % (void or "none"),
      "Routing step: %d layouts (changed boards x (repaired x3 + unrepaired control x3)), serial; unchanged boards keep record rows." % len(lay)]
(OUT / "table.md").write_text("\n".join(L) + "\n")
if "--dry" in sys.argv:
    from eval import e2e
    b = ch[0]["board"]
    S = ROOT / REC / b / "place"
    w = OUT / "dry" / b
    p = e2e.copy_board(OUT / "out" / b / "placed.kicad_pcb", w / "in" / "placed.kicad_pcb")
    e2e.input_rules(S / "input.kicad_pcb", p)
    print("dry ok", b, Path(p).exists())
print(len(ch), "changed;", len(lay), "layouts; void", void)
