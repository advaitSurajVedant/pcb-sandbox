import re
p='router/fr_keepout/gridroute.py'
s=open(p).read()
old_a=s[s.index("    bb = board.GetBoardEdgesBoundingBox()\n"):s.index("    netcode = None\n")]
new_a='''    bb = board.GetBoardEdgesBoundingBox()
    pitch = int(0.1 * MM)
    if "grid-fine" in sys.argv[10:]:  # v36 (pcb-nbpp): 0.05 mm pitch inside a window around the two items
        items0 = {}
        for it in list(board.GetTracks()) + list(board.GetPads()):
            items0[it.m_Uuid.AsString()] = it
        if ua not in items0 or ub not in items0:
            print(json.dumps({"ok": False, "error": "items not found"}))
            return
        pa, pb = items0[ua].GetPosition(), items0[ub].GetPosition()
        mg = int(FINE_MARGIN_MM * MM)
        x0, x1 = max(bb.GetX(), min(pa.x, pb.x) - mg), min(bb.GetRight(), max(pa.x, pb.x) + mg)
        y0, y1 = max(bb.GetY(), min(pa.y, pb.y) - mg), min(bb.GetBottom(), max(pa.y, pb.y) + mg)
        pitch = int(0.05 * MM)
        if ((x1 - x0) // pitch + 1) * ((y1 - y0) // pitch + 1) > FINE_CELLS:
            print(json.dumps({"ok": False, "error": "window too big"}))
            return
        bb = pcbnew.BOX2I(_V(x0, y0), _V(x1 - x0, y1 - y0))
    while ((bb.GetWidth() // pitch) + 1) * ((bb.GetHeight() // pitch) + 1) > 1_500_000:
        pitch = int(pitch * 1.25)
    ox, oy = bb.GetX(), bb.GetY()
    W, H = bb.GetWidth() // pitch + 1, bb.GetHeight() // pitch + 1
'''
s=s.replace(old_a,new_a)
s=s.replace("def main():\n","FINE_MARGIN_MM = 12.0\nFINE_CELLS = 1_500_000\n\n\ndef main():\n",1)
open(p,'w').write(s)
p='router/fr_keepout/fallback.py'
s=open(p).read()
s=s.replace('''GRID_RULES = False''','''GRID_FINE = False   # v36 (pcb-nbpp): a connection with "no path" is tried again at 0.05 mm pitch in a window around it
GRID_RULES = False''',1)
s=s.replace('''    def route_pair(src: Path, dst: Path, net, ua, ub, cap) -> dict:
        try:
            p = subprocess.run(["/usr/bin/python3", str(GRIDROUTE), str(src), str(dst), net, ua, ub,
                                str(minima["min_track_width"]), str(minima["min_clearance"]),
                                str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)]
                               + grid_extra_args(),
                               capture_output=True, text=True, timeout=cap + 15)
            return json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception as e:  # noqa: BLE001 - optional pass
            return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:100]}"}
''','''    def route_pair(src: Path, dst: Path, net, ua, ub, cap, fine=False) -> dict:
        try:
            p = subprocess.run(["/usr/bin/python3", str(GRIDROUTE), str(src), str(dst), net, ua, ub,
                                str(minima["min_track_width"]), str(minima["min_clearance"]),
                                str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)]
                               + grid_extra_args() + (["grid-fine"] if fine else []),
                               capture_output=True, text=True, timeout=cap + 15)
            res = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception as e:  # noqa: BLE001 - optional pass
            return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:100]}"}
        if not res.get("ok") and res.get("error") == "no path" and GRID_FINE and not fine:
            info["fine_tried"] = info.get("fine_tried", 0) + 1
            res = route_pair(src, dst, net, ua, ub, cap, fine=True)
            if res.get("ok"):
                info["fine_ok"] = info.get("fine_ok", 0) + 1
        return res
''',1)
open(p,'w').write(s)
p='router/fr_keepout/__main__.py'
s=open(p).read()
s=s.replace('''    if "--grid-legal" in a:''','''    if "--grid-fine" in a:  # v36 (pcb-nbpp)
        a.remove("--grid-fine")
        fallback.GRID_FINE = True
    if "--grid-legal" in a:''',1)
open(p,'w').write(s)
