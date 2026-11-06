import sys, json
short0 = sys.argv[1]
sys.argv = ["x", short0, "30"]
exec(open("scripts/e385_subset.py").read().split('if __name__')[0])
import e385_fix
t2, st = e385_fix.fix_wiring(orig)
print(st, flush=True)
text = t2
print("fixed whole:", start_count([]), "(before: see s5.md)", flush=True)
