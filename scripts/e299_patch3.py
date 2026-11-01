p = "router/fr_keepout/lane_ribbon.py"
s = open(p).read()
s = s.replace('''    APPLIED[:] = good
    for ln in good:''', '''    APPLIED[:] = good
    if os.environ.get("E299_FIXALL") == "1":  # step 5: a lane with no stand-ins goes in whole as fixed wire of its real net,
        # so Freerouting cannot route through copper that is put back after it (those clashes cost legalize 112 wires)
        for ln in lanes:
            tok = toks.get(ln["net"])
            if ln.get("skip") is not True and ln in good or not tok or len(ln["pts"]) < 2:
                continue
            wires += "    (wire (path %s %d  %s)(net %s)(type fix))\\n" % (
                ln["layer"], int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in ln["pts"]), tok)
            FIXED_WHOLE.append(ln["net"])
    for ln in good:''')
s = s.replace('''TOKS: dict = {}''', '''FIXED_WHOLE: list = []  # E299 step 5: nets of lanes exported whole as fixed wire
TOKS: dict = {}''', 1)
open(p, "w").write(s)
