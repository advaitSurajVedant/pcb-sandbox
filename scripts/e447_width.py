"""E447: at E446 far/open-field decisions, does the part have (i) one gap >= ribbon width, (ii) >= n gaps each >= one trunk?
Run: /usr/bin/python3 scripts/e447_width.py  (reuses e445/e446 helpers; writes runs/builder/e447/). Informational; geometry only."""
import json, math, os, collections, statistics, importlib.util
src = open('scripts/e445_gaps.py').read().rsplit('\nmain()', 1)[0]
exec(compile(src, 'e445', 'exec'), globals())
spec = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py')
AP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(AP)
INP = {'Aleste': 'data/boards/pcbench__Aleste-520EX_aleste/input.kicad_pcb',
       'karabas-nano': 'data/boards/pcbench__karabas-nano_karabas-nano-revB/input.kicad_pcb'}
O = 'runs/builder/e447/'
E446 = json.load(open('runs/builder/e446/rows.json'))['rows']


def main3():
    os.makedirs(O, exist_ok=True)
    res, out, samples = {}, ['# E447 s1: ribbon width vs pad gaps at far decisions (informational; geometry only)', ''], []
    for name in BOARDS:
        pads, des, ours = load(name)
        key = BOARDS[name][0]
        plan = json.load(open('data/trunks/%s.json' % key))
        w = statistics.median(s['w'] for s in plan['segments'])
        b = pcbnew.LoadBoard(BOARDS[name][1])
        c = pcbnew.ToMM(b.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance())
        pitch = w + c
        trunk = set(s[3] for s in ours)
        G = []
        for i, j in gaps_of(pads):
            a, bb = pads[i], pads[j]
            G.append(dict(fp=a['fp'], F=a['F'] and bb['F'], B=a['B'] and bb['B'], nets=(a['net'], bb['net']),
                          mid=((a['x'] + bb['x']) / 2, (a['y'] + bb['y']) / 2),
                          width=math.dist((a['x'], a['y']), (bb['x'], bb['y'])) - a['r'] - bb['r']))
        byfp = collections.defaultdict(list)
        for g in G:
            byfp[g['fp']].append(g)
        # ribbon size at (net, fp): trunks of the same designer ribbon that cross a gap at that fp (from E446 part-b rows)
        br = AP.bundles_only(INP[name])['list']
        net_rib = {}
        for bi, r in enumerate(br):
            for n in r['nets']:
                net_rib[n] = bi
        rib_fp_n = {}
        for r in E446:
            if r['board'] == name and r['part'] == 'b':
                rib_fp_n[(r['ribbon'], r['fp'])] = r['trunks']
        trunk_w = w + 2 * c
        cnt = collections.Counter()
        for r in E446:
            if r['board'] != name or r['part'] != 'a' or r['cat'] not in ('other_far', 'open_field'):
                continue
            n_t = rib_fp_n.get((net_rib.get(r['net']), r['fp']), 1)
            gs = byfp[r['fp']]
            rw = n_t * pitch + c
            i_ok = any(g['width'] >= rw for g in gs)
            fit = [g for g in gs if g['width'] >= trunk_w]
            ii_ok = len(fit) >= n_t
            k = r['cat']
            cnt[(k, 'dec')] += 1
            if n_t >= 2:
                cnt[(k, 'multi')] += 1
                cnt[(k, 'multi_i')] += i_ok
                cnt[(k, 'multi_ii')] += ii_ok
                cnt[(k, 'multi_ii_not_i')] += (ii_ok and not i_ok)
            else:
                cnt[(k, 'single_ii')] += ii_ok
            samples.append(dict(board=name, net=r['net'], fp=r['fp'], cat=k, n=n_t, ribbon_w=round(rw, 2), maxgap=round(max([g['width'] for g in gs] or [0]), 2),
                                fit=len(fit), ngaps=len(gs), dmin=r['dmin']))
        res[name] = dict(w=w, c=c, pitch=round(pitch, 3), trunk_w=round(trunk_w, 3), **dict(('%s_%s' % k, v) for k, v in cnt.items()))
        out.append('## %s  (trunk w %.2f, clearance %.2f, pitch %.2f, one-trunk gap >= %.2f)' % (name, w, c, pitch, trunk_w))
        out.append('| decisions | far | open field |')
        out.append('|---|---|---|')
        for lab, kk in (('all decisions', 'dec'), ('ribbon of 2+ trunks at the part', 'multi'), ('(i) one gap >= ribbon width', 'multi_i'),
                        ('(ii) >= n gaps each fits one trunk', 'multi_ii'), ('(ii) holds but (i) not', 'multi_ii_not_i'),
                        ('single-trunk decisions with a fitting gap', 'single_ii')):
            out.append('| %s | %d | %d |' % (lab, cnt[('other_far', kk)], cnt[('open_field', kk)]))
        out.append('')
    json.dump(dict(res=res, samples=samples), open(O + 'rows.json', 'w'), indent=0)
    open(O + 's1.md', 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


main3()
