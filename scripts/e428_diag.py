"""E428 s4: per open, stage-1 status. Prints compact table, writes runs/builder/e428/s4-data.json"""
import json, hashlib, re, collections
from pathlib import Path
W = Path('runs/builder/e428/s2/work'); O = Path('runs/builder/e428/s2')
B = {'120-channel': 'kitspace_120-channel-test-board', 'PSLab': 'kitspace_PSLab', 'P8000': 'P8000_WDC_Emulator_P8000_WDC_Emulator'}
out = {}
for lab, n in B.items():
    d = W / (n + '-on'); a = json.load(open(O / ('aut_%s.json' % n)))
    sp = json.load(open('data/blocks/%s.json' % hashlib.sha1((d / 'input.kicad_pcb').read_bytes()).hexdigest()[:16]))
    intra = set(sp['intra'])
    ses = (d / 'fr-work/stage1.ses').read_text()
    seg = ses[ses.find('(network_out'):]
    routed = set()
    for m in re.finditer(r'\(net\s+("[^"]*"|\S+)(.*?)(?=\n\s*\(net\s|\Z)', seg, re.S):
        if '(wire' in m.group(2) or '(via' in m.group(2):
            routed.add(m.group(1).strip('"'))
    c = collections.Counter()
    for o in a['list']:
        k = ('in' if o['net'] in intra else 'between') + ('/s1-routed' if o['net'] in routed else '/s1-left' if o['net'] in intra else '')
        c[(o['class'], k)] += 1
    out[lab] = {'s1_routed_nets': len(routed & intra), 'intra': len(intra), 'opens': {'%s|%s' % k: v for k, v in c.items()}}
    print(lab, out[lab]['s1_routed_nets'], '/', len(intra), dict(c))
json.dump(out, open('runs/builder/e428/s4-data.json', 'w'), indent=1)
