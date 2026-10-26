import sys, time, json, glob
sys.argv = ['x', 'karabas-nano', '1', '0', '1']
src = open('scripts/e132_relay.py').read().rsplit('\nrun(', 1)[0]
exec(src)
a = json.load(open([x for x in glob.glob(AUT + 'pcbench__*.json') if NAMES['karabas-nano'] in x][0]))
W = ROOT + '/' + a['routed']
T = Path('runs/builder/e132/p.kicad_pcb')
b0 = pcbnew.LoadBoard(W)
zn = zone_nets(b0)
STUBS.update(stubs(b0))
npads = {}
for fp in b0.GetFootprints():
    for pd in fp.Pads():
        npads[pd.GetNetname()] = npads.get(pd.GetNetname(), 0) + 1
print(len(STUBS))
for it in [i for i in a['list'] if i['class'] == 'wires'][:5]:
    t = time.time()
    win, v40, bund, fixed = window_of(W, it['net'], it['blockers'], zn, npads)
    pc = {n: net_pads(b0, n) for n in win}
    oc = tuple(_end(it['net'], it[k]) for k in ('a', 'b'))
    r = trial(W, T, it['net'], win, v40 + ['@open'], pc, oc)
    print(it['net'], len(win), sum(len(mst(pc[n])) for n in win), r, round(time.time() - t, 1), globals().get('LAST'), flush=True)
