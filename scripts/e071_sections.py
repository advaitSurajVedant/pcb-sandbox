"""E071 step 1 part A: how scattered are schematic sections, ours (bar run) vs designer. Informational.
Section = sheet of each footprint if the board has 2+ sheets, else each part with 8+ pads plus the parts tied to it
by 2+ nets (a part joins the chip it shares most nets with). Scatter = box area of section's parts / board area."""
import json, statistics, collections
import pcbnew
R = 'runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/place-v2-rs2/'
B = 'data/boards/placement/'

def info(path):
    b = pcbnew.LoadBoard(path)
    bb = b.GetBoardEdgesBoundingBox()
    area = max(bb.GetWidth() * bb.GetHeight() / 1e12, 1e-6)
    parts = {}
    for f in b.GetFootprints():
        bx = f.GetBoundingBox(False)
        nets = set(p.GetNetname() for p in f.Pads() if p.GetNetname() and not p.GetNetname().startswith('unconn'))
        parts[f.GetReference()] = dict(sheet=f.GetSheetname() or f.GetSheetfile() or '', box=(bx.GetLeft() / 1e6, bx.GetTop() / 1e6, bx.GetRight() / 1e6, bx.GetBottom() / 1e6),
                                       npads=len(list(f.Pads())), nets=nets)
    return area, parts

def sections(parts):
    sheets = set(p['sheet'] for p in parts.values())
    if len(sheets) >= 2:
        s = collections.defaultdict(list)
        for r, p in parts.items(): s[p['sheet']].append(r)
        return 'sheet', dict(s)
    netcount = collections.Counter(n for p in parts.values() for n in p['nets'])
    sig = {r: {n for n in p['nets'] if 2 <= netcount[n] <= 5} for r, p in parts.items()}  # skip power-like fat nets
    chips = [r for r, p in parts.items() if p['npads'] >= 8]
    s = {c: [c] for c in chips}
    for r in parts:
        if r in s: continue
        best = max(chips, key=lambda c: len(sig[r] & sig[c]), default=None)
        if best and len(sig[r] & sig[best]) >= 2: s[best].append(r)
    return 'chip', s

def scatter(parts, secs, area):
    out = {}
    for k, rs in secs.items():
        if len(rs) < 2: continue
        x0 = min(parts[r]['box'][0] for r in rs); y0 = min(parts[r]['box'][1] for r in rs)
        x1 = max(parts[r]['box'][2] for r in rs); y1 = max(parts[r]['box'][3] for r in rs)
        out[k] = (x1 - x0) * (y1 - y0) / area
    return out

rows = [json.loads(l) for l in open(R + 'rows.jsonl')]
res = {}
for r in rows:
    bd = r['board']
    try:
        a_o, p_o = info(R + bd + '/place/placed.kicad_pcb')
        a_d, p_d = info(B + bd + '/reference.kicad_pcb')
        kind, secs = sections(p_d)
        so, sd = scatter(p_o, secs, a_o), scatter(p_d, secs, a_d)
        ratios = [so[k] / sd[k] for k in so if k in sd and sd[k] > 1e-9]
        res[bd] = dict(clean=bool(r['tiers']['clean_pass']), kind=kind, nsec=len(ratios),
                       median_ratio=round(statistics.median(ratios), 3) if ratios else None,
                       ours_med=round(statistics.median(so.values()), 4) if so else None,
                       designer_med=round(statistics.median(sd.values()), 4) if sd else None)
    except Exception as e:
        res[bd] = dict(error=str(e)[:80])
json.dump(res, open('runs/builder/e071/sections.json', 'w'), indent=1)
ok = [v for v in res.values() if v.get('median_ratio') is not None]
unc = [v for v in ok if not v['clean']]
print(json.dumps(dict(boards=len(res), scored=len(ok), errors=sum('error' in v for v in res.values()),
                      unclean=len(unc), unclean_ratio_gt1_3=sum(v['median_ratio'] > 1.3 for v in unc),
                      all_ratio_gt1_3=sum(v['median_ratio'] > 1.3 for v in ok),
                      median_ratio=round(statistics.median(v['median_ratio'] for v in ok), 2) if ok else None)))
