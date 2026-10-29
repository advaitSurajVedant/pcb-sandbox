"""E200 step 1 check (python3): ribbons raw.json + DRC of ribbons-only board vs bare input -> runs/builder/e200/ribbons.json"""
import json
import subprocess
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[1]
O = R / "runs/builder/e200"
SF = R / "runs/structure-freeze/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB"


def drc(pcb, out):
    subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out), str(pcb)],
                   capture_output=True, timeout=500)
    v = json.loads(Path(out).read_text())["violations"]
    return Counter(x["type"] for x in v), v


raw = json.load(open(O / "raw.json"))
bc, _ = drc(SF / "input.kicad_pcb", O / "drc_bare.json")
rc, rv = drc(O / "ribbons.kicad_pcb", O / "drc_ribbons.json")
new = {k: rc[k] - bc.get(k, 0) for k in set(rc) | set(bc) if rc[k] != bc.get(k, 0)}
bl = json.load(open(R / "runs/builder/e198/ribbons.json"))["blocked"]
nets = set(raw["nets"])
per = [dict(net=b["net"], blockers=b["blockers"], ribboned=[x for x in b["blockers"] if x in nets]) for b in bl]
hit = sum(1 for p in per if p["ribboned"])
allb = {x for b in bl for x in b["blockers"]}
out = dict(rows=len(raw["rows"]), groups=sum(len(r["groups"]) for r in raw["rows"]),
           groups_laid=sum(1 for r in raw["rows"] for g in r["groups"] if g["laid"]),
           wires=raw["wires"], designer=dict(wires=138, groups=26), ours_v40=dict(wires=87, groups=21),
           drc_bare=dict(bc), drc_ribbons=dict(rc), drc_new=new, blocked_opens=len(per), blocked_with_ribboned_blocker=hit,
           blocker_nets=len(allb), blocker_nets_ribboned=len(allb & nets), per_open=per, rows_detail=raw["rows"])
(O / "ribbons.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k not in ("per_open", "rows_detail")}))
