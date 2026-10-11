"""pcb-2zca step 2/3: per board (P side), pad_to_mask_clearance vs the default-class clearance given to Freerouting,
beside the count of solder_mask_bridge track-vs-pad errors in table2 (both sides). Writes mask_vs_clearance.tsv."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/fr-illegal"
P = ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1"
ids = json.loads((ROOT / "eval/suites/place-v1.json").read_text())["ids"]
rows = [json.loads(x) for x in (OUT / "table2.jsonl").read_text().splitlines() if x]
tr = {}
for r in rows:
    if r["type"] == "solder_mask_bridge" and "track" in (r["A"]["kind"], r["B"]["kind"]):
        tr[(r["board"], r["side"])] = tr.get((r["board"], r["side"]), 0) + 1
lines = ["board\tpad_to_mask\tdsn_default_clearance_mm\tdsn_min_clearance_mm\tmask_track_H\tmask_track_P\tdeleted_P"]
for b in ids:
    w = P / b / "fr-work"
    pcb = (w / "input.kicad_pcb").read_text(errors="replace")
    m = re.search(r"\(pad_to_mask_clearance ([-\d.]+)\)", pcb)
    dsn = (w / "board.dsn").read_text(errors="replace")
    cl = [float(x) / 1000 for x in re.findall(r"\(clearance ([\d.]+)\)", dsn)]
    log = [x for x in (P / b / "router.log").read_text().splitlines() if x.startswith("{")]
    dl = json.loads(log[-1]).get("legalize", {}).get("deleted", "")
    lines.append("\t".join(map(str, [b, m.group(1) if m else "0(default)", cl[0] if cl else "", min(cl) if cl else "",
                                     tr.get((b, "H"), 0), tr.get((b, "P"), 0), dl])))
(OUT / "mask_vs_clearance.tsv").write_text("\n".join(lines) + "\n")
print("\n".join(l for l in lines if l.split("\t")[4] != "0" or l.split("\t")[5] != "0" or l.split("\t")[1] not in ("0(default)",))[:1800])
