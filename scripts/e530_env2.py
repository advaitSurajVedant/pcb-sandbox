"""E530: diff the settings JSON line and stage lines of the two karabas logs. <=20 lines."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
a = R / "runs/eval/fr-keepout@v70-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/candidate.log"
b = R / "runs/builder/e526/job/work/s0-notrunk/log.txt"
def cfg(f):
    for ln in open(f, errors="replace"):
        if ln.lstrip().startswith("{") and '"router"' in ln:
            try: return json.loads(ln)
            except Exception: pass
ca, cb = cfg(a), cfg(b)
ks = sorted(set(ca) | set(cb))
d = [(k, ca.get(k), cb.get(k)) for k in ks if ca.get(k) != cb.get(k)]
print("keys", len(ks), "differ", len(d))
for k, x, y in d[:12]: print(" ", k, "REF=", str(x)[:60], "E526=", str(y)[:60])
la = [l for l in open(a, errors="replace")]; lb = [l for l in open(b, errors="replace")]
print("lines", len(la), len(lb))
sa = {l.strip()[:60] for l in la}; sb = {l.strip()[:60] for l in lb}
print("only REF", [x for x in la if x.strip()[:60] not in sb][:4])
print("only E526", [x for x in lb if x.strip()[:60] not in sa][:4])
