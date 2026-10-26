import sys, glob, json, collections
import pcbnew
a = json.load(open(glob.glob("runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2/pcbench__*%s*.json" % sys.argv[1])[0]))
b = pcbnew.LoadBoard(a["routed"])
ds = b.GetDesignSettings()
c = collections.Counter()
for n in b.GetNetsByName().values():
    k = ds.m_NetSettings.GetEffectiveNetClass(n.GetNetname())
    c[(n.GetNetClassName(),k.GetClearance(), k.GetTrackWidth(), k.GetViaDiameter())] += 1
print(c.most_common(8))
pc = collections.Counter()
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetLocalClearance():
            pc[p.GetLocalClearance()] += 1
print(pc.most_common(4), ds.m_MinClearance, ds.m_TrackMinWidth, len(b.Zones()))
tw = collections.Counter(t.GetWidth() for t in b.GetTracks() if t.GetClass() == "PCB_TRACK")
print(tw.most_common(5))
