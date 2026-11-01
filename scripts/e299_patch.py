import re
p="router/fr_keepout/lane_rollback.py"
s=open(p).read()
s=s.replace('''def rollback(board_path, lanes_path, report_path=None, neighbours=False) -> dict:''','''def escalate(lanes, res, pads, tracks_by_net, margin=0.2) -> dict:
    """E299 round 3: every lane of each bus (group) that still has a lane not joined goes out, plus every other net with
    copper within `margin` + half width of the straight pad-to-pad corridor of those lanes. pads[k] = (pad_a, pad_b)."""
    groups = {lanes[k].get("group") for k in res["rolled"]}
    take = {k for k, ln in enumerate(lanes) if ln.get("group") in groups}
    nets = []
    for k in sorted(take):
        if lanes[k]["net"] not in nets:
            nets.append(lanes[k]["net"])
    cross = []
    for k in sorted(take):
        a, b = pads[k][0][:2], pads[k][1][:2]
        for net, tl in tracks_by_net.items():
            if net in nets or net in cross or not net:
                continue
            if any(_sd(t[0], a, b) <= margin + t[3] / 2 or _sd(t[1], a, b) <= margin + t[3] / 2 or _segx(t[0], t[1], a, b)
                   for t in tl):
                cross.append(net)
    return dict(res, rolled=sorted(take), nets=nets + cross, open_n=len(res["rolled"]), crossing=cross)


def _segx(p1, p2, q1, q2) -> bool:
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, q1) * o(p1, p2, q2) < 0 and o(q1, q2, p1) * o(q1, q2, p2) < 0


def rollback(board_path, lanes_path, report_path=None, neighbours=False, whole_bus=False) -> dict:''')
s=s.replace('''    if neighbours:
        res = widen(lanes, res)
''','''    if whole_bus:
        res = escalate(lanes, res, pads, tr)
    elif neighbours:
        res = widen(lanes, res)
''')
s=s.replace('def run(board, work, neighbours=False)','def run(board, work, neighbours=False, whole_bus=False)')
s=s.replace('''(["--neighbours"] if neighbours else []),''','''(["--neighbours"] if neighbours else []) + (["--whole-bus"] if whole_bus else []),''')
s=s.replace('''"--neighbours" in sys.argv)''','''"--neighbours" in sys.argv, "--whole-bus" in sys.argv)''')
s=s.replace('''d.pop("joined", None)''','''d.pop("joined", None)
        d["crossing_n"] = len(d.get("crossing", []))''')
open(p,"w").write(s)

p="router/fr_keepout/__main__.py"
s=open(p).read()
anchor='''            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:
                info["stub"] = stub.stub_starved('''
new='''            if (os.environ.get("E299_ESCALATE") == "1" and os.environ.get("E298_ROLLBACK") == "1" and rolled
                    and (work / "lanes.json").exists()):
                # E299 round 3 (default off): buses with a lane still open go out whole with the nets in their corridor
                try:
                    shutil.copyfile(out, work / "pre_round3.kicad_pcb")
                    r3 = lane_rollback.run(out, work, whole_bus=True)
                    info["round3"] = r3
                    if r3.get("rolled_n") and r3.get("open_n"):
                        info["round3"]["reroute"] = reroute.reroute(
                            out, board, work / "input.kicad_pcb", inp, work, [],
                            budget_s - (time.monotonic() - t0) - REROUTE_MARGIN_S, NO_FANOUT, clr_floor=clr_floor)
                    pre = reroute._score(work / "pre_round3.kicad_pcb", work / "input.kicad_pcb", work)
                    post = reroute._score(out, work / "input.kicad_pcb", work)
                    info["round3"]["score_pre"], info["round3"]["score_post"] = pre, post
                    if post >= pre or not r3.get("open_n"):  # kept only if strictly better
                        shutil.copyfile(work / "pre_round3.kicad_pcb", out)
                        info["round3"]["reverted"] = True
                except Exception as e:  # noqa: BLE001
                    info["round3"] = {"error": str(e)[:120]}
                    if (work / "pre_round3.kicad_pcb").exists():
                        shutil.copyfile(work / "pre_round3.kicad_pcb", out)
                snaps.snap(out, "round3")
'''
assert s.count(anchor)==1
s=s.replace(anchor,new+anchor)
open(p,"w").write(s)
