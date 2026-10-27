import re
p='router/fr_keepout/e148_pick.py'
s=open(p).read()
a=s.index('def key(')
b=s.index('def main(')
newkey='''RULE_TYPES = ("clearance", "hole_clearance", "copper_edge_clearance", "track_width", "via_diameter", "annular_width",
              "drill_out_of_range", "hole_to_hole", "tracks_crossing", "items_not_allowed", "item_on_disabled_layer")


def key(board: Path, inp: Path) -> tuple:
    """(shorts, opens + nets touched by a clearance/track/via-rule error, errors, vias): lower is better.
    Illegal copper never counts as routed, so a net with a rule error counts as open."""
    from eval import sexpr
    r = drc.run(board, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    bt = r["by_type"]
    shorts = bt.get("shorting_items", {}).get("error", 0)
    errs, _ = metrics._error_count(r)
    nets = metrics.item_nets(sexpr.parse_file(board))
    bad = set()
    for v in r["report"].get("violations") or []:
        if v.get("type") in RULE_TYPES and metrics._is_error(v):
            bad |= {nets.get(it.get("uuid"), "") for it in v.get("items") or []}
    bad.discard("")
    vias = board.read_text(errors="ignore").count("(via ")
    return (shorts, r["unconnected"] + len(bad), errs, vias)


def _start(name, env, w, inp, b, seed, flags):
    w.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        src = inp.with_suffix(ext)
        if src.exists():
            shutil.copyfile(src, w / ("input" + ext))
    return subprocess.Popen(
        [sys.executable, "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
         str(int(b)), seed] + flags, env=dict(os.environ, **env), stdout=open(w / "log.json", "w"),
        stderr=open(w / "err.log", "w"))


'''
s=s[:a]+newkey+s[b:]
# arms by plan mode
s=s.replace('''ARMS = {"v40": {}, "plan15": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": "K15"}}''',
'''PLAN_ARM = "L" if os.environ.get("PCB_E148_PLAN") == "e149" else "K15"  # e149 needs PCB_E149_P / PCB_E149_THR set
ARMS = {"v40": {}, "plan15": {"PCB_E136": "1", "PCB_E138_ARM": "A", "PCB_E140_ARM": PLAN_ARM}}
SEQ = os.environ.get("PCB_E148_SEQ") == "1"  # plan arm first (half of the arm budget), then v40 with all the time left''')
old=s[s.index('    procs = {}'):s.index('    keys, best = {}, None')]
new='''    procs, used = {}, {}
    if SEQ:  # plan arm first, capped at half of the arm budget; v40 gets what is left (stops on no progress)
        ta = time.monotonic()
        p = _start("plan15", ARMS["plan15"], work / "plan15", inp, b / 2, seed, flags)
        try:
            p.wait(timeout=b / 2 * 1.15)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        used["plan15"] = round(time.monotonic() - ta, 1)
        left = max(10.0, budget - reserve - (time.monotonic() - t0))
        used["v40_budget"] = round(left, 1)
        tb = time.monotonic()
        p = _start("v40", ARMS["v40"], work / "v40", inp, left, seed, flags)
        p.wait()
        used["v40"] = round(time.monotonic() - tb, 1)
    else:
        for name, env in ARMS.items():
            procs[name] = _start(name, env, work / name, inp, b, seed, flags)
        for p in procs.values():
            p.wait()
'''
s=s.replace(old,new)
s=s.replace('"arm_budget_s": b,','"arm_budget_s": b, "seq": SEQ, "used": used,')
open(p,'w').write(s)
