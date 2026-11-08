"""E428 dry table: per target board and v63 run (c1..c3), nets in one block vs between blocks, and the wires+free opens by side.
System python3 (pcbnew). Reads data/blocks/<sha1>.json (scripts/e428_split.py). Writes runs/builder/e428/dry.json."""
import json, hashlib
from pathlib import Path
import pcbnew

mm = pcbnew.ToMM
B = {'120-channel': 'kitspace_120-channel-test-board', 'Aleste': 'Aleste-520EX_aleste', 'karabas': 'karabas-nano_karabas-nano-revB',
     'PSLab': 'kitspace_PSLab', 'P8000': 'P8000_WDC_Emulator_P8000_WDC_Emulator'}
rows = {}
for lab, n in B.items():
    r = {}
    for c in (1, 2, 3):
        f = 'runs/autopsy/fr-keepout@v63-e14-c%d/dev-v2-rs2/pcbench__%s.json' % (c, n)
        d = json.load(open(f))
        inp = d['input']
        sp = json.load(open('data/blocks/%s.json' % hashlib.sha1(Path(inp).read_bytes()).hexdigest()[:16]))
        blk, intra = sp['part_block'], set(sp['intra'])
        b = pcbnew.LoadBoard(inp)
        pads = {}
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname():
                    pads.setdefault(p.GetNetname(), []).append((mm(p.GetPosition().x), mm(p.GetPosition().y), fp.GetReference()))

        def own(net, pt):
            q = pads.get(net)
            return min(q, key=lambda z: (z[0] - pt[0]) ** 2 + (z[1] - pt[1]) ** 2)[2] if q else None
        wf = {'in': 0, 'between': 0}
        other = 0
        cover_nets = 0
        for o in d['list']:
            ra, rb = own(o['net'], o['a']), own(o['net'], o['b'])
            side = 'in' if (ra and rb and blk[ra] == blk[rb]) else 'between'
            if o['class'] in ('wires', 'free'):
                wf[side] += 1
                if o['net'] in intra:
                    cover_nets += 1   # stage 1 routes this net's wires first
            else:
                other += 1
        r['c%d' % c] = {'opens': len(d['list']), 'wf_in': wf['in'], 'wf_between': wf['between'], 'wf_on_stage1_nets': cover_nets, 'other_cause': other}
    r['nets_in_block'] = len(sp['intra'])
    r['nets_between'] = len(sp['between'])
    rows[lab] = r
Path('runs/builder/e428/dry.json').write_text(json.dumps(rows, indent=1))
for k, v in rows.items():
    print(k, 'intra', v['nets_in_block'], 'between', v['nets_between'], *['%s in/btw/stage1 %d/%d/%d' % (c, v[c]['wf_in'], v[c]['wf_between'], v[c]['wf_on_stage1_nets']) for c in ('c1', 'c2', 'c3')])
