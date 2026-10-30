"""E223 step 2 (a): rip one bundle's pin-to-pin copper, let Freerouting route those nets back (rest locked). Print opens/DRC.
usage: /usr/bin/python3 scripts/e223_harness.py <bundle idx> [secs]"""
import json
import shutil
import sys

sys.path.insert(0, "router")
import bundle_after as B  # noqa: E402

D = B.ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
inp = B.ROOT / "runs/builder/e209/rib/input.kicad_pcb"
plan = json.loads((B.ROOT / "runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB/plan.json").read_text())
k = int(sys.argv[1])
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 60
bd = plan["bundles"][k]
w = B.ROOT / ("runs/builder/e223/harness/b%d" % k)
w.mkdir(parents=True, exist_ok=True)
cur = w / "cur.kicad_pcb"
shutil.copyfile(D / "routed.kicad_pcb", cur)
B.copy_rules(D / "routed.kicad_pcb", cur)
a0 = B.autopsy(cur, inp, w / "a0.json")
d0 = B.drc(cur, w / "d0.json")
rp = w / "ripped.kicad_pcb"
n = B.rip(cur, rp, {x: [bd["ends_a"][i], bd["ends_b"][i]] for i, x in enumerate(bd["nets"])})
fr = B.fr_cleanup(rp, set(bd["nets"]), secs, w / "fr.kicad_pcb")
a1 = B.autopsy(fr, inp, w / "a1.json")
d1 = B.drc(fr, w / "d1.json")
print(json.dumps(dict(ripped=n, opens=[a0["opens"], a1["opens"]], drc0=d0, drc1=d1)))
