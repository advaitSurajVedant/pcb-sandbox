p = "router/e475_launch.py"
s = open(p).read()
a = s.index('"""', 3) + 3
head = '''"""E475 step 3: karabas-nano, plain v63 vs v63 + 6 bus wires (J5-RN5 x3, RN5-U6 x3) laid pin to pin and kept fixed, same job.
usage: tools/gpu-run e475 uv run python router/e475_launch.py [--frac 1.0] [--tag s3] [--dry]
Arms: plain (E329_PLAN_DIR=data/trunks, as v63); e475 (E322_TRUNKS=data/trunks-e475/karabas.json, E329_TRUNK_TYPE=fix: the plan from
scripts/e475_plan.py, 72 segments, no vias, fixed through Freerouting). Rows: runs/builder/e475/<tag>/rows.jsonl (opens, classes, vias,
side-by-side mm via tools/autopsy bundles_only for the 5 sets, at the import snapshot and final). Exit 1 unless all arms have status ok."""'''
s = head + s[a:]
s = s.replace('default="s4"', 'default="s3"').replace("E329_PLAN_DIR=data/trunks-e475 E329_TRUNK_TYPE", "E329_TRUNK_TYPE")
s = s.replace('print("rows ->"', 'print("time budget per arm", bud, "s (frac", a.frac, "of the e14 record); arms in parallel, wall about", int(bud * 1.3 + 300), "s")\n        print("rows ->"')
open(p, "w").write(s)
