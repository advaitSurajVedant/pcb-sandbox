import sys, json, glob
sys.argv = ['x', 'karabas-nano', '1', '0', '1']
src = open('scripts/e132_relay.py').read().rsplit('\nrun(', 1)[0]
exec(src)
import router.bundle_finish.blocked as BL
a = json.load(open([x for x in glob.glob(AUT + 'pcbench__*.json') if NAMES['karabas-nano'] in x][0]))
W = ROOT + '/' + a['routed']
A, B = (132.98, 91.3075, 0), (130.0475, 103.41, 0)
b = pcbnew.LoadBoard(W)
ds = b.GetDesignSettings()
nc0 = ds.m_NetSettings.GetDefaultNetclass()
print('default', nc0.GetTrackWidth() / 1e6, nc0.GetClearance() / 1e6, ds.m_TrackMinWidth / 1e6, ds.m_MinClearance / 1e6, BL._pitch(b))
for k, v in ds.m_NetSettings.GetNetclasses().items():
    print(k, v.GetTrackWidth() / 1e6, v.GetClearance() / 1e6)


def p2(b):
    ds = b.GetDesignSettings()
    nc = ds.m_NetSettings.GetDefaultNetclass()
    return max(nc.GetTrackWidth() or 0, ds.m_TrackMinWidth) / 1e6, max(nc.GetClearance() or 0, ds.m_MinClearance) / 1e6


BL._pitch = p2
m = Model(W, SCALE, CMIN, None)
r = m.solve('/MD7', A[:2], B[:2], EXP, A[2], B[2], strict=True)
print(m.w, m.c, {k: v for k, v in r.items() if k not in ('path', 'members')})
