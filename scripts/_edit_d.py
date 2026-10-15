p='scripts/lanes_trial.py'
s=open(p).read()
old='''    (wd / ("result_%s.json" % which)).write_text'''
new='''    if "D" in which:
        (wd / "D").mkdir(exist_ok=True)
        t = time.monotonic()
        res["D"] = route(wd / "lanes.kicad_pcb", wd / "D/out.kicad_pcb", budget)
        res["D_s"] = round(time.monotonic() - t)
    (wd / ("result_%s.json" % which)).write_text'''
s=s.replace(old,new,1).replace('"B_s", "C_s")','"B_s", "C_s", "D_s")')
open(p,'w').write(s)
