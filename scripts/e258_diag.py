import sys, json, math
sys.path.insert(0, 'scripts')
import e255_split as e5
ap = e5.ap
from pathlib import Path
d = Path('runs/builder/e258') / sys.argv[1]
b = ap.parse_board(d / 'final.kicad_pcb')
sb = ap._segs_by_net(b)
for n in sys.argv[2:]:
    ss = sb.get(n) or []
    print(n, len(ss), 'len', round(sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in ss), 1), 'layers', {s[5] for s in ss}, 'w', {s[4] for s in ss})
    for s in ss[:6]: print('  ', [round(x, 2) if isinstance(x, float) else x for x in s])
a, c = sb.get(sys.argv[2]), sb.get(sys.argv[3])
print('sbs', ap._side_by_side(a, c, pitch=0.5))
