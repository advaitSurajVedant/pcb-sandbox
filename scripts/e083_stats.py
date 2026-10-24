import sys, json, collections
sys.path.insert(0, 'tools')
import autopsy as A
R = 'runs/eval/fr-keepout@v34-e9-r3/dev-v2-rs/'
for bn in ['pcbench__kitspace_PSLab', 'pcbench__kitspace_120-channel-test-board']:
    j = json.load(open('runs/autopsy/fr-keepout@v34-e9-r3/dev-v2-rs/%s.json' % bn))
    b = A.parse_board(R + bn + '/s0/routed.kicad_pcb')
    pads_of = collections.defaultdict(list)
    for p in b['pads']:
        if p[7]: pads_of[b['nets'][p[7]]].append(p)
    c = collections.Counter()
    for o in j['list']:
        if o['class'] != 'via': continue
        pa = A._pad_at(pads_of[o['net']], *o['a']); pb = A._pad_at(pads_of[o['net']], *o['b'])
        c[(len(b['layers']), pa and pa[6], pb and pb[6], bool(pa and pa[8]), bool(pb and pb[8]))] += 1
    print(bn, dict(c))
