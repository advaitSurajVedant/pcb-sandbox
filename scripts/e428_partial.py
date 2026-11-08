"""E428 partial read: autopsy + block split + DRC + stage-1 log lines for finished boards.
python3 scripts/e428_partial.py  -> writes runs/builder/e428/s2/partial.json, prints <=20 lines."""
import json, subprocess, hashlib, re, os, collections, tempfile
from pathlib import Path
W = Path('runs/builder/e428/s2/work')
OUT = Path('runs/builder/e428/s2')
B = {'120-channel': 'kitspace_120-channel-test-board', 'P8000': 'P8000_WDC_Emulator_P8000_WDC_Emulator', 'PSLab': 'kitspace_PSLab', 'Aleste': 'Aleste-520EX_aleste', 'karabas': 'karabas-nano_karabas-nano-revB'}
res = {}
for lab, n in B.items():
    d = W / (n + '-on')
    r = {}
    aj = OUT / ('aut_%s.json' % n)
    if True:
        p = subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'board', str(d / 'routed.kicad_pcb'), '--input', str(d / 'input.kicad_pcb'), '--json', str(aj)], capture_output=True, text=True)
        r['aut_err'] = p.stderr[-200:]
    try:
        a = json.loads(aj.read_text())
    except Exception as e:
        a = {}
        r['aut_fail'] = str(e)[:100]
    r['aut_keys'] = list(a)[:12]
    lst = a.get('list', [])
    r['opens'] = len(lst)
    r['by_class'] = dict(collections.Counter(o['class'] for o in lst))
    try:
        sp = json.load(open('data/blocks/%s.json' % hashlib.sha1((d / 'input.kicad_pcb').read_bytes()).hexdigest()[:16]))
        r['split_ok'] = True
    except Exception as e:
        sp = None
        r['split_ok'] = str(e)[:80]
    if sp:
        import pcbnew
        mm = pcbnew.ToMM
        b = pcbnew.LoadBoard(str(d / 'input.kicad_pcb'))
        pads = {}
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname():
                    pads.setdefault(p.GetNetname(), []).append((mm(p.GetPosition().x), mm(p.GetPosition().y), fp.GetReference()))
        blk = sp['part_block']
        c = collections.Counter()
        for o in lst:
            q = pads.get(o['net'])
            own = lambda pt: min(q, key=lambda z: (z[0] - pt[0]) ** 2 + (z[1] - pt[1]) ** 2)[2] if q else None
            ra, rb = own(o['a']), own(o['b'])
            side = 'in' if (ra and rb and blk[ra] == blk[rb]) else 'between'
            c[side + ('_wf' if o['class'] in ('wires', 'free') else '_other')] += 1
        r['split'] = dict(c)
    o = os.path.join(tempfile.gettempdir(), 'e428p.json')
    subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--severity-error', '--format', 'json', '-o', o, str(d / 'routed.kicad_pcb')], capture_output=True)
    try:
        dd = json.load(open(o))
        r['drc'] = dict(collections.Counter(v['type'] for v in dd['violations']))
        r['drc_unconnected'] = len(dd.get('unconnected_items', []))
    except Exception as e:
        r['drc'] = str(e)[:80]
    lg = (d / 'log.txt').read_text(errors='replace').splitlines()
    r['log_lines'] = len(lg)
    r['log_stage'] = [l[:160] for l in lg if re.search(r'stage|block|unrouted', l, re.I)][:6]
    res[lab] = r
(OUT / 'partial.json').write_text(json.dumps(res, indent=1))
for k, v in res.items():
    print(k, json.dumps({x: v[x] for x in ('opens', 'by_class', 'split', 'drc', 'drc_unconnected') if x in v}))
