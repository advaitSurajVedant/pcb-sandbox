"""E100: for nets the oracle puts on a layer, how many pads of those nets are on that layer (system python, pcbnew)."""
import collections
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "scripts")
import e098_measure as m
from router.bundle_core import corridor
for b in m.BOARDS:
    p = f"runs/builder/e077/run/{b}/arm0/input.kicad_pcb"
    corridor.SRC["path"] = p
    ol = corridor._oracle_layers()
    c = collections.Counter()
    for x0, y0, x1, y1, net, ls, two in m.pads(p):
        if net in ol:
            c["pad_on_oracle_layer" if ol[net] in ls else "pad_NOT_on_oracle_layer"] += 1
    print(b, dict(c))
