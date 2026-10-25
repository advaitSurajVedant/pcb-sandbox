p = "router/fr_keepout/__main__.py"
s = open(p).read()
s = s.replace("bundle_step, detour,", "bundle_step, powerfirst, detour,", 1)
a = '    ses1_text = ""\n    if STAGED:'
assert s.count(a) == 1
s = s.replace(a, '''    pw_info = None
    if powerfirst.applies(inp):  # E095: power trunks of our own first, Freerouting routes the signals around them
        text, pw_info = powerfirst.prepare(board, text, work)
        info["power_first"] = pw_info
        if pw_info.get("applied"):
            snaps.snap(work / "power.kicad_pcb", "power_trunks")
''' + a, 1)
b = '        res = kicad_py.run("import-ses", board, ses, out)\n        info["import"] = {k: v for k, v in res.items() if k != "ok"}\n'
assert s.count(b) == 1
s = s.replace(b, b + '''        if pw_info and pw_info.get("applied"):
            pw_info["merged"] = powerfirst.merge_back(out, work)
''', 1)
c = '    if "--retry-left" in a:  # pcb-n5fn (v40)'
assert s.count(c) == 1
s = s.replace(c, '''    if "--power-first" in a:  # E095
        a.remove("--power-first")
        powerfirst.ENABLED = True
''' + c, 1)
open(p, "w").write(s)
