"""E197: DRC of the bare starter board vs the same board with stubs; prints new errors by type. Writes runs/builder/e197/drc_compare.json"""
import json
import shutil
import subprocess
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[1]
W = R / "runs/builder/e197"
SF = R / "runs/structure-freeze/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB"


def drc(pcb, out):
    subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out), str(pcb)],
                   capture_output=True, text=True, timeout=900)
    d = json.loads(Path(out).read_text())
    return Counter(v["type"] for v in d["violations"]), d


(W / "bare").mkdir(parents=True, exist_ok=True)
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    shutil.copyfile(SF / ("input" + ext), W / "bare" / ("input" + ext))
cb, db = drc(W / "bare/input.kicad_pcb", W / "drc_bare.json")
cs, ds = drc(W / "stubbed/input.kicad_pcb", W / "drc_stubs.json")


def key(v):
    return (v["type"], tuple(sorted(i.get("description", "")[:60] for i in v.get("items", []))))


kb = Counter(key(v) for v in db["violations"])
ks = Counter(key(v) for v in ds["violations"])
new = ks - kb
res = dict(bare=dict(cb), stubs=dict(cs), new_errors=sum(new.values()), new_by_type=dict(Counter(k[0] for k in new.elements())),
           shorts_bare=cb.get("shorting_items", 0), shorts_stubs=cs.get("shorting_items", 0),
           unconnected_bare=len(db.get("unconnected_items", [])), unconnected_stubs=len(ds.get("unconnected_items", [])))
(W / "drc_compare.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
