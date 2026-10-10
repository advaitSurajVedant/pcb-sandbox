"""Which copper of a routed board is in each fr-work board (by uuid). Informational helper for pcb-3yu."""
import glob
import os
import sys

sys.path.insert(0, os.getcwd())

from eval import geom, sexpr


def cu(p):
    return {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(p))}


routed, work = sys.argv[1], sys.argv[2]
r = cu(routed)
print("routed copper", len(r))
for f in sorted(glob.glob(work + "/*.kicad_pcb")):
    c = cu(f)
    print(f.split("/")[-1], len(c), "in routed", len(r & c), "routed not in it", len(r - c))
