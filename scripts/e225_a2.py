"""E225 step 2: arm A2 = bundle_after --room --fr-s 60 --cross-cost 6 --max-cut 8, chunks of <=4 bundles, each from the previous final.
usage: e225_a2.py <short board name>. Out: runs/builder/e225/pcbench__<short>/A2/(c<i>/, run.json, bundles.jsonl)"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
short = sys.argv[1]
bid = "pcbench__" + short
EV = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2" / bid / "s0"
W = ROOT / "runs/builder/e225" / bid
D = W / "A2"
D.mkdir(parents=True, exist_ok=True)
plain, plan = W / "plain_input.kicad_pcb", W / "plan/plan.json"
DES = ROOT / "runs/fixtures" / short / "raw.kicad_pcb"
pl = json.load(open(plan))["bundles"]
n = len(pl)
order = sorted(range(n), key=lambda k: -(pl[k]["wires"] if isinstance(pl[k]["wires"], int) else len(pl[k]["wires"])))
src = EV / "routed.kicad_pcb"
t0 = time.time()
rows = []
for ci in range(0, n, 4):
    ch = order[ci:ci + 4]
    o = D / ("c%d" % (ci // 4))
    if not (o / "final.kicad_pcb").exists():
        subprocess.run(["/usr/bin/python3", "router/bundle_after.py", str(src), str(plain), str(plan), str(o), "--room", "--fr-s", "60",
                        "--cross-cost", "6", "--max-cut", "8", "--only", ",".join(map(str, ch))],
                       cwd=ROOT, capture_output=True, text=True, timeout=3000)
    src = o / "final.kicad_pcb"
    for line in open(o / "bundles.jsonl"):
        rows.append(json.loads(line))
with open(D / "bundles.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(dict(r, board=short)) + "\n")
fin = D / "final.kicad_pcb"
shutil.copyfile(src, fin)
for ext in (".kicad_pro", ".kicad_dru"):
    s = (EV / "routed.kicad_pcb").with_suffix(ext)
    if s.exists():
        shutil.copyfile(s, fin.with_suffix(ext))
res = dict(board=bid, arm="A2", bundles_total=n, accepted=sum(bool(r.get("accepted")) for r in rows), total_s=round(time.time() - t0, 1))


def sub(c):
    return subprocess.run(c, cwd=ROOT, capture_output=True, text=True, timeout=900)


sub([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(D / "drc.json"), str(fin)])
sub(["python3", "tools/autopsy.py", "board", str(fin), "--input", str(plain), "--json", str(D / "autopsy.json")])
sub(["python3", "tools/autopsy.py", "bundles", str(plain), "--routed", str(fin), "--designer", str(DES), "--json", str(D / "bundles.json")])
try:
    dj = json.load(open(D / "drc.json"))
    res["drc_viol"] = len(dj.get("violations", [])) + len(dj.get("unconnected_items", []))
    aj = json.load(open(D / "autopsy.json"))
    res["opens"] = aj.get("open", aj.get("opens", aj.get("n_open")))
    bj = json.load(open(D / "bundles.json"))
    res.update({k: bj[k] for k in ("bundles", "ours_mm", "designer_mm", "kept_mm", "score", "ours_vias_grouped") if k in bj})
except Exception as e:
    res["err"] = str(e)
(D / "run.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
