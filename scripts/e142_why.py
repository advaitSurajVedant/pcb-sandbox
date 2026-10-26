import sys, re
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "scripts"))
import e142_plan
name = "karabas-nano_karabas-nano-revB"
plan, _ = e142_plan.plan_nets(Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb")
t = (root / "runs/builder/e142/tab-" + name if False else root / "runs/builder/e142" / ("tab-" + name) / "board.dsn").read_text()
toks = set(re.findall(r'"[^"]*"|[^\s()"]+', t[t.find("(network"):]))
miss = [n for n in plan if n not in toks and '"%s"' % n not in toks]
print(len(miss), miss[:14])
for n in miss[:3]:
    print([l.strip()[:90] for l in t.splitlines() if n.replace("/", "") in l][:3])
