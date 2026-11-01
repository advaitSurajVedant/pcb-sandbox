import re
f = "router/fr_keepout/lane_room.py"
s = open(f).read()
s = s.replace("def check(board_path, lanes, via_r=VIA_R, near=NEAR) -> dict:", "def check(board_path, lanes, via_r=VIA_R, near=NEAR, ribbon=None) -> dict:")
s = s.replace("    pads = []\n    for fp in b.GetFootprints():", """    orig = lanes
    if ribbon:  # real lane copper: the tracks of the planner's ribbon board, one pseudo-lane per segment
        rb = pcbnew.LoadBoard(str(ribbon))
        clr = {l["net"]: l["clr"] for l in orig}
        lanes = [dict(net=t.GetNetname(), pts=[[t.GetStart().x / 1e6, t.GetStart().y / 1e6], [t.GetEnd().x / 1e6, t.GetEnd().y / 1e6]],
                      w=t.GetWidth() / 1e6, clr=clr.get(t.GetNetname(), 0.2))
                 for t in rb.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetNetname() in clr]
    pads = []
    for fp in b.GetFootprints():""", 1)
s = s.replace("""    return dict(walled=walled, dropped=sorted(dropped), dropped_nets=sorted({lanes[i]["net"] for i in dropped}), lanes=len(lanes))""",
"""    dn = {lanes[i]["net"] for i in dropped}
    di = [i for i, l in enumerate(orig) if l["net"] in dn]
    return dict(walled=walled, dropped=di, dropped_nets=sorted(dn), lanes=len(orig), segments=len(lanes))""")
s = s.replace("    board, lanes_p, out = sys.argv[1:4]", "    board, lanes_p, out = sys.argv[1:4]\n    rib = sys.argv[4] if len(sys.argv) > 4 else None")
s = s.replace("r = check(board, lanes)", "r = check(board, lanes, ribbon=rib)")
open(f, "w").write(s)
