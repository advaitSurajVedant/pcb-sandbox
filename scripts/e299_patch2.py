p = "router/fr_keepout/lane_rollback.py"
s = open(p).read()
s = s.replace('''def rollback(board_path, lanes_path, report_path=None, neighbours=False, whole_bus=False) -> dict:''',
'''def site_nets(lanes, nets_done, tr, sites, r=1.5, margin=0.3) -> list:
    """E299 step 5: lane nets with copper within `r` of an open connection's pad, or within `margin` of the straight line
    between its two pads (sites = [[(x, y), (x, y)]]), that are not out yet. These lanes may be what walls a via in."""
    lane_nets = {ln["net"] for ln in lanes}
    out = []
    for net in sorted(lane_nets):
        if net in nets_done or net in out:
            continue
        for t in tr.get(net, []):
            w = t[3] / 2
            if any(_sd(a, t[0], t[1]) - w <= r or _sd(b, t[0], t[1]) - w <= r
                   or _sd(t[0], a, b) - w <= margin or _sd(t[1], a, b) - w <= margin or _segx(t[0], t[1], a, b)
                   for a, b in sites):
                out.append(net)
                break
    return out


def rollback(board_path, lanes_path, report_path=None, neighbours=False, whole_bus=False, sites_path=None) -> dict:''')
s = s.replace('''    removed = 0
    for net in res["nets"]:''', '''    if sites_path and whole_bus:
        sites = [[tuple(a), tuple(c)] for a, c in json.load(open(sites_path))]
        extra = site_nets(lanes, set(res["nets"]), tr, sites)
        res["site_nets"] = extra
        res["nets"] = list(res["nets"]) + extra
    removed = 0
    for net in res["nets"]:''')
s = s.replace('''def run(board, work, neighbours=False, whole_bus=False) -> dict:''', '''def run(board, work, neighbours=False, whole_bus=False, sites=None) -> dict:''')
s = s.replace('''    rep = work / "rollback.json"
''', '''    rep = work / "rollback.json"
    if sites:
        (work / "sites.json").write_text(json.dumps(sites))
''')
s = s.replace('''+ (["--whole-bus"] if whole_bus else []),''', '''+ (["--whole-bus"] if whole_bus else []) + (["--sites", str(work / "sites.json")] if sites else []),''')
s = s.replace('''"--whole-bus" in sys.argv)''', '''"--whole-bus" in sys.argv,
                   sys.argv[sys.argv.index("--sites") + 1] if "--sites" in sys.argv else None)''')
open(p, "w").write(s)
p = "router/fr_keepout/__main__.py"
s = open(p).read()
s = s.replace('''                    r3 = lane_rollback.run(out, work, whole_bus=True)
''', '''                    sites = None
                    if os.environ.get("E299_SITE") == "1":  # step 5: lane nets around each open connection's pads go out too
                        from eval import drc as _drc
                        rep = _drc.run(out, rules_from=work / "input.kicad_pcb", return_report=True)["report"]
                        sites = [[[it["pos"]["x"], it["pos"]["y"]] for it in u["items"][:2]]
                                 for u in rep.get("unconnected_items") or [] if len(u.get("items") or []) >= 2]
                    r3 = lane_rollback.run(out, work, whole_bus=True, sites=sites)
''')
open(p, "w").write(s)
