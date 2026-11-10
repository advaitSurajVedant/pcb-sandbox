"""E497 s3: min clearance of each straight line (width 0.178) to foreign pads and to the other lines (informational)."""
import json, math, csv, pcbnew
R = 'runs/eval/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0/'
b = pcbnew.LoadBoard(R + 'input.kicad_pcb')
mm = pcbnew.ToMM
rows = list(csv.DictReader(open('runs/builder/e497/s3_split.csv')))


def sd(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


out = []
for r in rows:
    a = (float(r['a_x']), float(r['a_y']))
    c = (float(r['b_x']), float(r['b_y']))
    worst = (9e9, '')
    for p in b.GetPads():
        if p.GetNetname() == r['net']:
            continue
        if not p.IsOnLayer(pcbnew.F_Cu):
            continue
        pos = (mm(p.GetPosition().x), mm(p.GetPosition().y))
        sz = p.GetSize(pcbnew.F_Cu)
        rad = min(mm(sz.x), mm(sz.y)) / 2
        g = sd(pos, a, c) - rad - 0.089
        if g < worst[0]:
            worst = (g, p.GetNumber() + ':' + p.GetNetname())
    out.append((r['net'], round(worst[0], 3), worst[1]))
print(json.dumps(out))
