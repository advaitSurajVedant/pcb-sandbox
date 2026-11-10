import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1]); out = []
for p in b.GetPads():
    c = p.GetPosition(); s = p.GetSize()
    out.append(dict(net=p.GetNetname(), x=c.x/1e6, y=c.y/1e6, w=s.x/1e6, h=s.y/1e6, ref=p.GetParentFootprint().GetReference(), pad=p.GetNumber(), th=p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH))
json.dump(out, open(sys.argv[2], "w")); print(len(out))
