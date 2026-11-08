import json, sys, math
import numpy as np
import pcbnew
from scipy.cluster.hierarchy import linkage, fcluster

A = 'runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/'
mm = pcbnew.ToMM


def sheet(fp):
    parts = [x for x in fp.GetPath().AsString().split('/') if x]
    return parts[0] if len(parts) >= 2 else 'root'


def blocks_for(fps):
    sh = {r: sheet(f) for r, f in fps.items()}
    if len(set(sh.values())) >= 2:
        return sh, 'sheet'
    refs = list(fps)
    if len(refs) < 3:
        return {r: 'c0' for r in refs}, 'spatial'
    pts = np.array([[mm(fps[r].GetPosition().x), mm(fps[r].GetPosition().y)] for r in refs])
    diag = math.hypot(*(pts.max(0) - pts.min(0)))
    lab = fcluster(linkage(pts, 'average'), 0.25 * diag, 'distance')
    return {r: 'c%d' % l for r, l in zip(refs, lab)}, 'spatial'


def seg_out(a, b, box, n=8):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    out = 0
    for i in range(n):
        t = (i + .5) / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        if not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
            out += L / n
    return out, L


def do(f):
    d = json.load(open(f))
    b = pcbnew.LoadBoard(d['input'])
    fps = {x.GetReference(): x for x in b.GetFootprints()}
    blk, method = blocks_for(fps)
    bb = b.GetBoardEdgesBoundingBox()
    area = max(mm(bb.GetWidth()) * mm(bb.GetHeight()), 1)
    boxes, members = {}, {}
    for r, k in blk.items():
        members.setdefault(k, []).append(r)
        bx = fps[r].GetBoundingBox()
        c = [mm(bx.GetLeft()), mm(bx.GetTop()), mm(bx.GetRight()), mm(bx.GetBottom())]
        o = boxes.get(k)
        boxes[k] = c if o is None else [min(o[0], c[0]), min(o[1], c[1]), max(o[2], c[2]), max(o[3], c[3])]
    share = {k: (v[2] - v[0]) * (v[3] - v[1]) / area for k, v in boxes.items()}
    netfp, padpos = {}, {}
    for r, fp in fps.items():
        for p in fp.Pads():
            n = p.GetNetname()
            if not n:
                continue
            netfp.setdefault(n, set()).add(r)
            padpos.setdefault(n, []).append((mm(p.GetPosition().x), mm(p.GetPosition().y), r))
    intra = {n for n, s in netfp.items() if len(s) >= 2 and len({blk[r] for r in s}) == 1}
    span = {n for n, s in netfp.items() if len(s) >= 2 and len({blk[r] for r in s}) > 1}

    def own(n, pt):
        q = padpos.get(n)
        if not q:
            return None
        return min(q, key=lambda z: (z[0] - pt[0]) ** 2 + (z[1] - pt[1]) ** 2)[2]

    cnt = {'in': {}, 'between': {}}
    in_shares = []
    for o in d['list']:
        ra, rb = own(o['net'], o['a']), own(o['net'], o['b'])
        w = 'in' if (ra and rb and blk[ra] == blk[rb]) else 'between'
        cnt[w][o['class']] = cnt[w].get(o['class'], 0) + 1
        if w == 'in' and o['class'] in ('wires', 'free'):
            in_shares.append(share[blk[ra]])
    db = pcbnew.LoadBoard(d['designer'])
    net2blk = {n: blk[next(iter(netfp[n]))] for n in intra}
    tot = out = 0
    for t in db.GetTracks():
        n = t.GetNetname()
        if n not in net2blk or t.Type() != pcbnew.PCB_TRACE_T:
            continue
        s, e = t.GetStart(), t.GetEnd()
        o_, L = seg_out((mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)), boxes[net2blk[n]])
        out += o_
        tot += L
    wf = lambda c: c.get('wires', 0) + c.get('free', 0)
    big = sorted(members.items(), key=lambda kv: -len(kv[1]))
    return {'board': d['board'].replace('pcbench__', ''), 'method': method, 'blocks': len(members),
            'parts_per_block_top': [len(v) for _, v in big[:8]],
            'box_share_top': [round(share[k], 2) for k, _ in big[:8]],
            'nets_intra': len(intra), 'nets_span': len(span),
            'opens_total': len(d['list']), 'opens_in_block': cnt['in'], 'opens_between': cnt['between'],
            'wires_free_in': wf(cnt['in']), 'wires_free_between': wf(cnt['between']),
            'wires_free_in_compact_lt40': len([s for s in in_shares if s < 0.4]),
            'designer_intra_cu_mm': round(tot, 1),
            'designer_intra_cu_outside_pct': round(100 * out / tot, 1) if tot else None}


names = sys.argv[1:] or ['Aleste-520EX_aleste', 'karabas-nano_karabas-nano-revB', 'kitspace_PSLab',
                         'P8000_WDC_Emulator_P8000_WDC_Emulator',
                         'OpenHardwareExG_Shield_OpenHardwareExG_Shield', 'kitspace_120-channel-test-board',
                         'kitspace_BalthazarKeyboard3-keycaps', 'nunchuk_rf_hw_NunchukRF_V3',
                         'ponchoeduciaaiot_ponchoeduciaaiot', 'pwm-2420-lus_pwm-2420-lus']
rows = []
for n in names:
    try:
        rows.append(do(A + 'pcbench__' + n + '.json'))
    except Exception as e:
        rows.append({'board': n, 'error': repr(e)[:150]})
json.dump(rows, open('runs/builder/e427/s1.json', 'w'), indent=1)
for r in rows:
    print(json.dumps(r)[:700])
