import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1])
ds = b.GetDesignSettings(); ns = ds.m_NetSettings
bb = b.GetBoardEdgesBoundingBox()
print("bbox mm", bb.GetWidth()/1e6, bb.GetHeight()/1e6, "tracks", len(b.GetTracks()), "zones", len(b.Zones()))
print("minclr", ds.m_MinClearance/1e6, "viamin", ds.m_ViasMinSize/1e6, ds.m_MinThroughDrill/1e6)
d = ns.GetDefaultNetclass(); print("default w", d.GetTrackWidth()/1e6, "clr", d.GetClearance()/1e6, "via", d.GetViaDiameter()/1e6, d.GetViaDrill()/1e6)
cnt = {}
for p in b.GetPads():
    cnt[p.GetNetname()] = cnt.get(p.GetNetname(), 0) + 1
for n in json.load(open("runs/builder/e094/pw.json")):
    c = ns.GetEffectiveNetClass(n)
    print(n, c.GetName(), c.GetTrackWidth()/1e6, c.GetClearance()/1e6, c.GetViaDiameter()/1e6, c.GetViaDrill()/1e6, "pads", cnt.get(n))
