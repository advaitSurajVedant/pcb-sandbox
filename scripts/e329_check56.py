import sys, os, glob
root = sys.argv[1]
sys.path.insert(0, root)
os.environ["PCB_E329"] = "1"
from router.fr_keepout import trunk_fix
assert trunk_fix.__file__.startswith(root), trunk_fix.__file__
rows = []
for f in sorted(glob.glob("runs/eval/fr-keepout@v57-e14-c2/dev-v2-rs2/*/s0/input.kicad_pcb")):
    p = trunk_fix.plan_for(f)
    rows.append((f.split("/")[-3].replace("pcbench__", ""), os.path.basename(p) if p else None))
hit = [r for r in rows if r[1]]
print(len(rows), "boards; plans:", hit)
