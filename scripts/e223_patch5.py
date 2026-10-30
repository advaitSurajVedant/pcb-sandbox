p = "router/bundle_after.py"
s = open(p).read()
s = s.replace("    if len(names) > maxnets:\n        return -1\n", "    Path(str(dst) + \".rm\").write_text(json.dumps(sorted(names)))\n    if len(names) > maxnets:\n        return -1\n")
s = s.replace('''                rec["room_nets"] = nc
''', '''                rec["room_nets"] = nc
                rec["room_would_cut"] = len(json.loads(Path(str(w / "roomed.kicad_pcb") + ".rm").read_text()))
''')
open(p, "w").write(s)
