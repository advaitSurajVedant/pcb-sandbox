"""One-off patch: add E298 round 2 (neighbour rollback) to lane_rollback.py and __main__.py."""
p = 'router/fr_keepout/lane_rollback.py'
s = open(p).read()
s = s.replace('def rollback(board_path, lanes_path, report_path=None) -> dict:', '''def widen(lanes, res) -> dict:
    """E298 round 2: add, for each lane not joined, its ribbon neighbours (one each side, same group, list order)."""
    take = set(res["rolled"])
    for k in res["rolled"]:
        for j in (k - 1, k + 1):
            if 0 <= j < len(lanes) and lanes[j].get("group") == lanes[k].get("group"):
                take.add(j)
    nets = []
    for k in sorted(take):
        if lanes[k]["net"] not in nets:
            nets.append(lanes[k]["net"])
    return dict(res, rolled=sorted(take), nets=nets, open_n=len(res["rolled"]))


def rollback(board_path, lanes_path, report_path=None, neighbours=False) -> dict:''')
s = s.replace('''    res = plan(lanes, tr, vi, pads)
    removed''', '''    res = plan(lanes, tr, vi, pads)
    if neighbours:
        res = widen(lanes, res)
    removed''')
s = s.replace('def run(board, work) -> dict:', 'def run(board, work, neighbours=False) -> dict:')
s = s.replace('str(work / "lanes.json"), str(rep)],', 'str(work / "lanes.json"), str(rep)] + (["--neighbours"] if neighbours else []),')
s = s.replace('out = rollback(sys.argv[1], sys.argv[2], sys.argv[3])', 'out = rollback(sys.argv[1], sys.argv[2], sys.argv[3], "--neighbours" in sys.argv)')
open(p, 'w').write(s)
p = 'router/fr_keepout/__main__.py'
s = open(p).read()
a = '''            snaps.snap(out, "reroute")
            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:'''
b = '''            snaps.snap(out, "reroute")
            if (os.environ.get("E298_ROUND2") == "1" and os.environ.get("E298_ROLLBACK") == "1" and rolled
                    and (work / "lanes.json").exists()):
                # E298 round 2 (default off): lanes still open take their ribbon neighbours out too; one more pass
                try:
                    shutil.copyfile(out, work / "pre_round2.kicad_pcb")
                    r2 = lane_rollback.run(out, work, neighbours=True)
                    info["round2"] = r2
                    if r2.get("rolled_n") and r2.get("open_n"):
                        info["round2"]["reroute"] = reroute.reroute(
                            out, board, work / "input.kicad_pcb", inp, work, [],
                            budget_s - (time.monotonic() - t0) - REROUTE_MARGIN_S, NO_FANOUT, clr_floor=clr_floor)
                    pre = reroute._score(work / "pre_round2.kicad_pcb", work / "input.kicad_pcb", work)
                    post = reroute._score(out, work / "input.kicad_pcb", work)
                    info["round2"]["score_pre"], info["round2"]["score_post"] = pre, post
                    if post > pre or not r2.get("open_n"):
                        shutil.copyfile(work / "pre_round2.kicad_pcb", out)
                        info["round2"]["reverted"] = True
                except Exception as e:  # noqa: BLE001
                    info["round2"] = {"error": str(e)[:120]}
                    if (work / "pre_round2.kicad_pcb").exists():
                        shutil.copyfile(work / "pre_round2.kicad_pcb", out)
                snaps.snap(out, "round2")
            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:'''
assert a in s
s = s.replace(a, b, 1)
open(p, 'w').write(s)

t = open('tests/test_e298_rollback.py').read()
t += '''

def test_widen_adds_neighbours_in_group():
    lanes = [{"net": n, "group": g} for n, g in [("A", 0), ("B", 0), ("C", 0), ("D", 1), ("E", 1)]]
    r = lr.widen(lanes, {"joined": [0, 2, 3, 4], "rolled": [1], "nets": ["B"]})
    assert r["rolled"] == [0, 1, 2] and r["nets"] == ["A", "B", "C"] and r["open_n"] == 1
    r = lr.widen(lanes, {"joined": [0, 1, 2, 4], "rolled": [3], "nets": ["D"]})
    assert r["rolled"] == [3, 4]
'''
open('tests/test_e298_rollback.py', 'w').write(t)
