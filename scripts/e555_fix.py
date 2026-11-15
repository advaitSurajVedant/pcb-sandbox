import re
p="router/e555_launch.py"
s=open(p).read()
s=s.replace('''    return ROOT / "runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2" / ("pcbench__" + b) / "s0"
''','''    hits = sorted(ROOT.glob("runs/eval/fr-keepout@v71-e14-*/dev-v2-rs2/pcbench__%s/s0/input.kicad_pcb" % b))
    assert hits, "no input for " + b
    return hits[0].parent
''')
open(p,"w").write(s)
