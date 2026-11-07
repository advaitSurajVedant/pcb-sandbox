"""E416 s1: split v65's dropped trunk runs by blocker status. Writes runs/builder/e416/s1.md (+ s1.json)."""
import json, os, importlib.util, collections
spec = importlib.util.spec_from_file_location('a', 'tools/autopsy.py')
a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
C = json.load(open('runs/builder/e398/crossings.json'))
NDROP = {'Aleste-520EX_aleste': 185, 'karabas-nano_karabas-nano-revB': 42}
O = 'runs/builder/e415/'
md = ['# E416 s1: v65 dropped trunk runs, blocker vs not (informational)\n',
      "Dropped = top-N ranked runs of E398 (Aleste 185, karabas 42). Blocker = a v63-c2 open (E397 autopsy) names that run's net within E398 hit distance. "
      'Bundle mm = designer side-by-side length kept (min(ours, designer)); v63 = mean of c1..c3, v65 = test run. '
      "Bundle loss is shared to a bundle's dropped runs by trunk mm.\n"]
res = {}
for b, n in NDROP.items():
    v = C['pcbench__' + b]
    ranked = v['runs_ranked']; dropped = ranked[:n]
    didx = {r['idx'] for r in dropped}
    hits = [h for h in v['hits'] if h['run'] in didx]
    hrun = collections.defaultdict(list)
    for h in hits:
        hrun[h['run']].append(h)
    wd = 'runs/builder/e398/s2/work/' + b
    d65 = a.autopsy(wd + '/routed.kicad_pcb', wd + '/input.kicad_pcb')
    open65 = {x['net'] for x in d65['list']}
    R = [json.load(open(O + b + '.v63' + c + '.json')) for c in ('c1', 'c2', 'c3')]
    v5 = json.load(open(O + b + '.v65.json'))

    def bm(r):
        m = {}
        for x in r['list']:
            k = (x['a'], x['b'])
            m[k] = m.get(k, 0) + min(x['ours_mm'], x['designer_mm'])
        return m
    m63 = [bm(r) for r in R]; m65 = bm(v5)
    net2b = {}
    for x in v5['list']:
        for nn in x['nets']:
            net2b.setdefault(nn, set()).add((x['a'], x['b']))
    acc = collections.defaultdict(lambda: {'blk': 0.0, 'non': 0.0, 'runs': 0, 'blkruns': 0})
    rows = []
    for r in dropped:
        bl = r['idx'] in hrun
        bs = net2b.get(r['net'], set())
        bun = sorted(bs)[0] if bs else None
        for k in bs:
            e = acc[k]; e['blk' if bl else 'non'] += r['mm'] / len(bs); e['runs'] += 1; e['blkruns'] += bl
        opens = sorted({h['open'] for h in hrun.get(r['idx'], [])})
        rows.append((r, bl, bun, opens))
    tot = {'blk': 0.0, 'non': 0.0}; lossb = []
    for k, e in acc.items():
        v63 = sum(m.get(k, 0) for m in m63) / 3; v65 = m65.get(k, 0)
        loss = v63 - v65; t = e['blk'] + e['non']
        fb = e['blk'] / t if t else 0
        lossb.append((k, v63, v65, loss, e['runs'], e['blkruns'], fb))
        tot['blk'] += loss * fb; tot['non'] += loss * (1 - fb)
    lossb.sort(key=lambda x: -x[3])
    touched = set(acc)
    untouched_loss = sum(sum(m.get(k, 0) for m in m63) / 3 - m65.get(k, 0) for k in set(m65) | set(m63[0]) if k not in touched)
    bo = {h['open'] for h in v['hits']}
    saved_all = sorted(o for o in bo if o not in open65)
    blkopens = {h['open'] for h in hits}
    saved_blk = sorted(o for o in blkopens if o not in open65)
    nb = sum(1 for x in rows if x[1])
    mmb = sum(x[0]['mm'] for x in rows if x[1]); mmn = sum(x[0]['mm'] for x in rows if not x[1])
    md.append('\n## %s\n' % b)
    md.append('- dropped runs %d (%.0f mm): blocker %d runs (%.0f mm), non-blocker %d runs (%.0f mm)' % (len(rows), mmb + mmn, nb, mmb, len(rows) - nb, mmn))
    md.append('- v63-c2 blocker opens (all hits) %d; named by a dropped run %d; of those absent from v65 opens: %d (%s)' % (len(bo), len(blkopens), len(saved_blk), ', '.join(saved_blk)))
    md.append('- all v63-c2 trunk-blocked opens closed in v65: %d of %d; v65 opens total %d' % (len(saved_all), len(bo), len(open65)))
    md.append('- bundle loss v63mean-v65 on bundles with dropped runs: blocker share %.0f mm, non-blocker share %.0f mm; on untouched bundles (net) %.0f mm' % (tot['blk'], tot['non'], untouched_loss))
    md.append('\nPer bundle (touched, by loss):\n\n| bundle | v63 mean mm | v65 mm | loss | dropped runs | blocker runs | blocker share of dropped mm |\n|-|-|-|-|-|-|-|')
    for k, v63, v65, loss, nr, nbk, fb in lossb[:15]:
        md.append('| %s->%s | %.0f | %.0f | %.0f | %d | %d | %.0f%% |' % (k[0], k[1], v63, v65, loss, nr, nbk, fb * 100))
    md.append('\nBlocker runs (all):\n\n| run | net | layer | mm | crossers | bundle | blocked opens | open in v65 |\n|-|-|-|-|-|-|-|-|')
    for r, bl, bun, opens in rows:
        if bl:
            md.append('| %d | %s | %s | %.1f | %d | %s | %s | %s |' % (r['idx'], r['net'], r['layer'], r['mm'], r['cross'], '%s->%s' % bun if bun else '-', '; '.join(opens), ','.join('y' if o in open65 else 'n' for o in opens)))
    md.append('\nNon-blocker runs: %d (full list in s1.json).' % (len(rows) - nb))
    res[b] = {'blk_mm': mmb, 'non_mm': mmn, 'loss_blk': tot['blk'], 'loss_non': tot['non'], 'untouched': untouched_loss,
              'rows': [{'idx': r['idx'], 'net': r['net'], 'mm': r['mm'], 'blocker': bl, 'bundle': bun, 'opens': o} for r, bl, bun, o in rows]}
os.makedirs('runs/builder/e416', exist_ok=True)
open('runs/builder/e416/s1.md', 'w').write('\n'.join(md) + '\n')
json.dump(res, open('runs/builder/e416/s1.json', 'w'))
print('\n'.join(l for l in md if l.startswith('- ')))
