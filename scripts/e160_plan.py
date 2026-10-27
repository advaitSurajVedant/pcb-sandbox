import re, glob, os, datetime, json

def ts(s):
    return datetime.datetime.strptime(s[:23], '%Y-%m-%d %H:%M:%S.%f').timestamp()

for run in ['e155', 'e148']:
    for b in ['kitspace_PSLab', 'kitspace_120-channel-test-board']:
        d = 'runs/e143/%s/pcbench__%s' % (run, b)
        print('==', run, b)
        tr = d + '/stages/trace.jsonl'
        if os.path.exists(tr):
            for l in open(tr):
                j = json.loads(l)
                print(' stage', j['stage'], j['t_s'])
        for f in sorted(glob.glob(d + '/fr-work/freerouting*.log')):
            t0 = None
            for l in open(f):
                if 'Auto-routing stage started' in l:
                    t0 = ts(l)
                    m = re.search(r'for (\d+) unrouted', l)
                    print(' ', os.path.basename(f), 'start', m.group(1) if m else '')
                m = re.search(r'pass #(\d+).*\((\d+) unrouted', l)
                if m and t0:
                    print('  ', os.path.basename(f), 'p', m.group(1), round(ts(l) - t0), 's', m.group(2))
        if os.path.exists(d + '/log.json'):
            j = json.load(open(d + '/log.json'))
            print(' log keys', list(j)[:25], j.get('total_s'), j.get('budget_s'))
