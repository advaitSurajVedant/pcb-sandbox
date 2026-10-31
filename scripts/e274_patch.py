"""E274: one-off patch of router/fr_keepout/__main__.py to add --narrow-ribbon."""
p = "router/fr_keepout/__main__.py"
s = open(p).read()
s = s.replace("powerfirst, detour,", "powerfirst, ribbon, detour,", 1)
old = '    ses1_text = ""\n    if STAGED:'
new = ('    rb_info = None\n'
       '    if ribbon.ENABLED:  # E274: unequal-pitch bundles laid as fixed narrow ribbons, Freerouting fans the ends\n'
       '        text, rb_info = ribbon.prepare(board, text, work)\n'
       '        info["narrow_ribbon"] = rb_info\n'
       '        if rb_info.get("applied"):\n'
       '            snaps.snap(work / "ribbon.kicad_pcb", "ribbons")\n') + old
assert old in s
s = s.replace(old, new, 1)
old = '        info["output"] = "routed"\n        snaps.snap(out, "import")'
assert old in s
s = s.replace(old, '        if rb_info and rb_info.get("applied"):\n            rb_info["merged"] = ribbon.merge_back(out, work)\n' + old, 1)
old = '    if "--power-first" in a:  # E095'
assert old in s
s = s.replace(old, '    if "--narrow-ribbon" in a:  # E274\n        a.remove("--narrow-ribbon")\n        ribbon.ENABLED = True\n' + old, 1)
open(p, "w").write(s)
