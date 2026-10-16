"""print fallback.added / fr_ripup.kept / final per route of a fastloop tag: owner_v30_log.py TAG"""
import json, sys, glob, re
for d in sorted(glob.glob(f"runs/builder/fr-keepout-v29/fixed/{sys.argv[1]}/*/r*")):
    t = open(d + "/log.txt").read()
    f = re.search(r'"fallback": \{"tried": (\d+), "added": (\d+)', t)
    k = re.search(r'"fr_ripup": .*?"kept": (\d+)', t)
    print(d.split("/")[-2][9:30], d[-2:], "fb tried/added", f.groups() if f else None, "ripup kept", k.group(1) if k else None)
