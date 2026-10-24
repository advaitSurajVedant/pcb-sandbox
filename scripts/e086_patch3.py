p = "router/e077_ceiling.py"
s = open(p).read()
s = s.replace('''    return dict(core_bus_nets_laid=len(laid), bus_nets=len(bus), core_seconds=secs, core_track_mm=round(mm),
                designer_track_mm=round(dmm), core_rc=r.returncode)''', '''    res = dict(core_bus_nets_laid=len(laid), bus_nets=len(bus), core_seconds=secs, core_track_mm=round(mm),
               designer_track_mm=round(dmm), core_rc=r.returncode)
    (d / "info.json").write_text(json.dumps(res))  # stdout is shared with swig leak chatter
    return res''')
s = s.replace('''        i3 = json.loads([x for x in p3.stdout.splitlines() if x.startswith("{")][-1])''',
 '''        i3 = json.loads((wd / "arm3" / "info.json").read_text())''')
open(p, "w").write(s)
