"""E352 step 2 -> runs/builder/e352/step2.txt. SF vs SR on the same boards: pooled/mean side-by-side, class table (own_earlier_legs split
three ways), ribbon share, lay seconds, KiCad clearance errors. python3 scripts/e352_table.py [SF SR]"""
import json, glob, collections, os, subprocess, sys
ARMS = sys.argv[1:] or ['SF', 'SR']
d = 'runs/builder/e346/'
split = {a: {r['board']: r for r in map(json.loads, open(d + 'rows_%s.jsonl' % a)) if r.get('board')} for a in ARMS}
lay = {}
for l in open(d + 'lay/rows.jsonl'):
    if l.strip():
        r = json.loads(l)
        if r.get('arm') in ARMS:
            lay[(r['arm'], r['board'])] = r   # last row wins
common = sorted(set.intersection(*[set(split[a]) for a in ARMS]))


def lcls(rt):
    if rt.get('noMgSame'): return 'own_net_legs(bug)'
    if rt.get('noMgOther'): return 'same_bundle_other_net_legs'
    if rt['noMg']: return 'own_earlier_legs_other'
    if rt['noLaid']: return 'other_bundles_laid_this_stage'
    if rt['big']: return 'window_12mm'
    if rt['bare']: return 'both_copper'
    if rt.get('bareW'): return 'search_clearance_doubled'
    if rt['bare40']: return 'window+copper'
    return 'walled_pads_edge'


out = ['boards in common: %d (of %s)' % (len(common), {a: len(split[a]) for a in ARMS})]
for a in ARMS:
    des = sum(split[a][b]['des'] for b in common); kept = sum(split[a][b]['kept'] for b in common)
    cov = [(lay[(a, b)]['coverage'] or 0) for b in common if (a, b) in lay]
    secs = sum((lay[(a, b)]['secs'] or 0) for b in common if (a, b) in lay)
    st = collections.Counter(lay[(a, b)]['status'] for b in common if (a, b) in lay)
    out.append('%s pooled side-by-side %.0f/%.0f = %.3f | mean coverage %.3f (%d boards) | lay secs %.0f | status %s' % (a, kept, des, kept / des, sum(cov) / max(len(cov), 1), len(cov), secs, dict(st)))
    cl = collections.Counter(); legc = collections.Counter(); legmm = collections.Counter()
    rs = collections.Counter(); grp_time = 0
    for b in common:
        f = d + 'lay/work/%s/%s/legs348.jsonl' % (b, a)
        if not os.path.exists(f): continue
        for l in open(f):
            j = json.loads(l)
            for k, v in (j.get('rib') or {}).items(): rs[k] += v if isinstance(v, (int, float)) else 0
            for g in j['legs']:
                if not g['ok']:
                    c = lcls(g['rt']); legc[c] += 1; legmm[c] += g['mm']
    # mm of designer side-by-side lost, by first failed leg class per net (as e350_table)
    for b in common:
        r = split[a][b]; f = d + 'lay/work/%s/%s/legs348.jsonl' % (b, a); netcls = {}
        if os.path.exists(f):
            for l in open(f):
                j = json.loads(l)
                for g in j['legs']:
                    if not g['ok'] and g['net'] not in netcls: netcls[g['net']] = lcls(g['rt'])
        for key, v in r.get('sa_net', {}).items():
            net, step = key.rsplit('|', 1)
            cl['S:' + netcls.get(net, 'unlogged') if step == 'S_nosearch' else step] += v
    out.append('  %s side-by-side mm lost by class: %s' % (a, json.dumps({k: round(v) for k, v in sorted(cl.items(), key=lambda x: -x[1])})))
    out.append('  %s failed legs (count, mm): %s' % (a, json.dumps({k: [legc[k], round(legmm[k])] for k in legc})))
    out.append('  %s ribbon: %s' % (a, json.dumps(dict(rs))))
    if a == 'SR' and rs['offset'] + rs['fallback']:
        out.append('  SR share of wires laid as offsets: %.3f (offset %d, fallback %d of ribbon candidates)' % (rs['offset'] / (rs['offset'] + rs['fallback']), rs['offset'], rs['fallback']))
tmp = os.environ.get('TMPDIR', '/tmp')
for a in ARMS:
    for key in ('Aleste', 'karabas-nano', 'Control_20Board', 'srambo_1_'):
        for b in glob.glob(d + 'lay/work/*' + key + '*'):
            js = tmp + '/drc352.json'
            subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', js, b + '/' + a + '/lay.kicad_pcb'], capture_output=True, timeout=300)
            try:
                n = len([x for x in json.load(open(js))['violations'] if x['type'] == 'clearance'])
            except Exception:
                n = 'err'
            out.append('DRC clearance %s %s: %s' % (a, os.path.basename(b)[:30], n))
os.makedirs('runs/builder/e352', exist_ok=True)
open('runs/builder/e352/step2.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
