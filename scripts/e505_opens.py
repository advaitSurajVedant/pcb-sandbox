import json, glob, re
R = 'runs/eval/fr-keepout@v67-e14-c1/dev-v2-rs2/'
res = {}
for b in ['OpenHardwareExG_Shield', 'P8000_WDC_Emulator', 'srambo_1']:
    a = json.load(open(glob.glob('runs/autopsy/fr-keepout@v67-e14-c1/dev-v2-rs2/*%s*.json' % b)[0]))
    free = [o for o in a['list'] if o['class'] == 'free']
    log = open(glob.glob(R + 'pcbench__%s_*/s0/fr-work/freerouting.log' % b)[0]).read()
    i = log.rfind('Auto-routing stage completed')
    seg = log[max(0, i - 3000):i]
    un = set(re.findall(r"Net '([^']+)' \(\d+ unrouted", seg))
    fnets = [o['net'] for o in free]
    d = dict(free=len(free), classes=a['classes'], fr1_unrouted_nets=sorted(un), free_nets=fnets)
    d['free_in_fr1_unrouted'] = sum(n in un for n in fnets)
    d['free_laid_then_lost'] = sum(n not in un for n in fnets)
    res[b] = d
    print(b, d['free'], a['classes'], 'fr1 unrouted', sorted(un)[:6], 'free in fr1:', d['free_in_fr1_unrouted'], 'lost later:', d['free_laid_then_lost'])
json.dump(res, open('runs/builder/e505/opens.json', 'w'))
