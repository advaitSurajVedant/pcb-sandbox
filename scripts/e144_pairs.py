"""E144 probe: for the part with most pads, where do its nets lead (direct, and through one 2-pad passive)?"""
import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
A = B.A
name = sys.argv[1]
inp = Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
bi = A.parse_board(inp)
own = A._pad_owners(str(inp))
npads = collections.Counter(it[2] for l in own.values() for it in l)
pn = collections.defaultdict(dict)   # ref -> net -> count
net_parts = collections.defaultdict(set)
for p in bi["pads"]:
    o = A._near(own, p[0], p[1])
    if o and p[7]:
        nm = bi["nets"][p[7]]
        pn[o[2]][nm] = pn[o[2]].get(nm, 0) + 1
        net_parts[nm].add(o[2])
chip = sys.argv[2] if len(sys.argv) > 2 else max(npads, key=npads.get)
direct = collections.Counter(); thru = collections.Counter(); nets_direct = collections.defaultdict(list)
for nm in pn[chip]:
    parts = net_parts[nm]
    if len(parts) > 6:
        continue
    for r in parts - {chip}:
        if npads[r] > 2:
            direct[r] += 1
        else:
            for nm2 in pn[r]:
                if nm2 != nm and len(net_parts[nm2]) <= 6:
                    for r2 in net_parts[nm2] - {r, chip}:
                        if npads[r2] > 2:
                            thru[r2] += 1
print(chip, npads[chip], "pads; nets", len(pn[chip]))
print("direct:", direct.most_common(6))
print("through one passive:", thru.most_common(8))
