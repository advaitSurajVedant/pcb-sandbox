p = 'scripts/section_route3.py'
s = open(p).read()
s = s.replace('''    text, dropped = R.keep_nets(text, set(nets))
    if os.environ.get("S4Z", "1") == "1":
        # zone nets (planes made signal layers) show up as dozens of open pins; keep one pin of each not-lifted one
        zb = pcbnew.LoadBoard(str(lifted))
        zn = {z.GetNetname() for z in zb.Zones() if not z.GetIsRuleArea()} - set(nets)
''', '''    zb = pcbnew.LoadBoard(str(lifted))
    ZALL.clear()
    ZALL.update(z.GetNetname() for z in zb.Zones() if not z.GetIsRuleArea())
    text, dropped = R.keep_nets(text, set(nets) - ZALL)
    if os.environ.get("S4Z", "1") == "1":
        # zone nets (planes made signal layers) show up as dozens of open pins: not routed, one pin kept,
        # their lifted copper is put back from the base board
        zn = set(ZALL)
''')
s = s.replace("OPEN_NETS = {}\n", "OPEN_NETS = {}\nZALL = set()\nBASE = [None]\n")
s = s.replace('''    merge(lifted, imp, nets, out, [-1e6, -1e6, 1e6, 1e6])
''', '''    merge(lifted, imp, set(nets) - ZALL, out, [-1e6, -1e6, 1e6, 1e6])
    if ZALL & set(nets):
        merge(out, BASE[0], ZALL & set(nets), out, box)
''')
s = s.replace("    OPEN_NETS.clear();", "    BASE[0] = base_b\n    OPEN_NETS.clear();")
open(p, 'w').write(s)
