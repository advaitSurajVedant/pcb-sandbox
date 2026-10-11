"""pcb-djlh check 3 (ii): count differing lines, v22 board.dsn vs the trial's G1 board.dsn, per strict board."""
import difflib
import json
import pathlib

R = pathlib.Path(__file__).resolve().parents[1]
out = {}
for d in sorted((R / "runs/builder/fr-v22").glob("pcbench__*")):
    a = d / "V1/fr-work/board.dsn"
    b = R / "runs/builder/fr-clearance-trial/dev-v2" / d.name / "G1/fr-work/board.dsn"
    if not a.exists() or not b.exists():
        continue
    df = [x for x in difflib.unified_diff(a.read_text().splitlines(), b.read_text().splitlines(), lineterm="", n=0)
          if x[:1] in "+-" and x[:3] not in ("+++", "---")]
    out[d.name] = {"differing_lines": len(df), "first": df[0][:60] if df else ""}
print(json.dumps(out, indent=1))
