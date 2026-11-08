"""E428: block split of a board -> data/blocks/<sha1>.json. System python3 (pcbnew). usage: e428_split.py <input.kicad_pcb>..."""
import sys, json, math, hashlib
from pathlib import Path
import numpy as np
import pcbnew
from scipy.cluster.hierarchy import linkage, fcluster

mm = pcbnew.ToMM


def blocks_for(fps):
    sh = {}
    for r, f in fps.items():
        p = [x for x in f.GetPath().AsString().split('/') if x]
        sh[r] = p[0] if len(p) >= 2 else 'root'
    if len(set(sh.values())) >= 2:
        return sh, 'sheet'
    refs = list(fps)
    if len(refs) < 3:
        return {r: 'c0' for r in refs}, 'spatial'
    pts = np.array([[mm(fps[r].GetPosition().x), mm(fps[r].GetPosition().y)] for r in refs])
    diag = math.hypot(*(pts.max(0) - pts.min(0)))
    lab = fcluster(linkage(pts, 'average'), 0.25 * diag, 'distance')
    return {r: 'c%d' % l for r, l in zip(refs, lab)}, 'spatial'


def split(path):
    b = pcbnew.LoadBoard(path)
    fps = {x.GetReference(): x for x in b.GetFootprints()}
    blk, method = blocks_for(fps)
    bb = b.GetBoardEdgesBoundingBox()
    area = max(mm(bb.GetWidth()) * mm(bb.GetHeight()), 1)
    boxes = {}
    for r, k in blk.items():
        x = fps[r].GetBoundingBox()
        c = [mm(x.GetLeft()), mm(x.GetTop()), mm(x.GetRight()), mm(x.GetBottom())]
        o = boxes.get(k)
        boxes[k] = c if o is None else [min(o[0], c[0]), min(o[1], c[1]), max(o[2], c[2]), max(o[3], c[3])]
    netfp = {}
    for r, fp in fps.items():
        for p in fp.Pads():
            if p.GetNetname():
                netfp.setdefault(p.GetNetname(), set()).add(r)
    intra, between, nblk = [], [], {}
    for n, s in netfp.items():
        if len(s) < 2:
            continue
        ks = {blk[r] for r in s}
        if len(ks) == 1:
            intra.append(n)
            nblk[n] = next(iter(ks))
        else:
            between.append(n)
    return {'method': method, 'blocks': len(boxes), 'intra': sorted(intra), 'between': sorted(between), 'net_block': nblk,
            'box': boxes, 'box_share': {k: round((v[2] - v[0]) * (v[3] - v[1]) / area, 3) for k, v in boxes.items()},
            'part_block': blk}


if __name__ == '__main__':
    for p in sys.argv[1:]:
        d = split(p)
        h = hashlib.sha1(Path(p).read_bytes()).hexdigest()[:16]
        d['input'] = p
        Path('data/blocks/%s.json' % h).write_text(json.dumps(d))
        print(h, d['method'], d['blocks'], len(d['intra']), len(d['between']), p.split('/')[-2])
