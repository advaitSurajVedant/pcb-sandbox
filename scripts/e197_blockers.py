"""E197: how many of karabas-nano's wire-blocked opens (v40 e14 r1 autopsy) list a blocker net with a pin on a long row.
Writes runs/builder/e197/stubs_check.json (merges stubs_raw.json, drc_compare.json, escape_numbers.json, this)."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
W = R / "runs/builder/e197"
raw = json.load(open(W / "stubs_raw.json"))
au = json.load(open(R / "runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json"))
rownets = {p["net"] for r in raw["rows"] for p in r["pads"]}
wires = [o for o in au["list"] if o["class"] == "wires"]
hit = [o for o in wires if any(b in rownets for b in o["blockers"])]
allb = sorted({b for o in wires for b in o["blockers"]})
blk = dict(opens=au["opens"], wire_blocked=len(wires), with_long_row_blocker=len(hit),
           blocker_nets=allb, blocker_nets_on_long_rows=[b for b in allb if b in rownets],
           per_open=[dict(net=o["net"], blockers=o["blockers"], on_row=[b for b in o["blockers"] if b in rownets]) for o in wires])
rows = [{k: v for k, v in r.items() if k != "pads"} for r in raw["rows"]]
drop = {}
for r in rows:
    for k, n in r["dropped"].items():
        drop[k] = drop.get(k, 0) + n
chk = dict(
    board="karabas-nano_karabas-nano-revB (scorer's prepared input)", rules=raw["rules"],
    rows_found=len(rows), pins_in_rows=sum(r["pins"] for r in rows), pins_stubbed=sum(r["stubbed"] for r in rows),
    pins_dropped=sum(r["pins"] - r["stubbed"] for r in rows), dropped_why=drop,
    stub_lengths_mm={str(k): sum(r["lengths"].get(k, 0) for r in rows) for k in sorted({k for r in rows for k in r["lengths"]})},
    via_spots_fit=sum(r["via_spots_fit"] for r in rows), via_spots_total=sum(r["stubbed"] for r in rows),
    layers_through_hole_rows={r["footprint"] + "/" + str(r["dir"]): r["layer"] + " (" + r["layer_source"] + ")" for r in rows if r["through_hole"]},
    rows=rows, drc=json.load(open(W / "drc_compare.json")), escape_ours_vs_designer=json.load(open(W / "escape_numbers.json")),
    blockers=blk)
for k in ("ours", "designer"):
    for r in chk["escape_ours_vs_designer"][k]["rows"]:
        pass
(W / "stubs_check.json").write_text(json.dumps(chk, indent=1))
print(json.dumps({k: chk[k] for k in ("rows_found", "pins_in_rows", "pins_stubbed", "pins_dropped", "via_spots_fit")}),
      json.dumps({k: blk[k] for k in ("opens", "wire_blocked", "with_long_row_blocker", "blocker_nets_on_long_rows")}))
