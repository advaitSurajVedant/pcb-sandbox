p='scripts/lanes_trial.py'
s=open(p).read()
old='''    (wd / ("result_%s.json" % which)).write_text'''
new='''    if "C" in which:
        from router.fr_keepout import keepout as _k
        orig = _k.patch_dsn
        _k.patch_dsn = lambda text, items: orig(text.replace("(type route)", "(type fix)"), items)
        nb = wd / "nolanes.kicad_pcb"
        for ext in ("", ".kicad_pro", ".kicad_dru"):
            sp = wd / ("bare.kicad_pcb" if not ext else "bare" + ext)
            if sp.exists():
                shutil.copyfile(sp, wd / ("nolanes.kicad_pcb" if not ext else "nolanes" + ext))
        (wd / "C").mkdir(exist_ok=True)
        t = time.monotonic()
        res["C"] = route(nb, wd / "C/out.kicad_pcb", budget)
        res["C_s"] = round(time.monotonic() - t)
        _k.patch_dsn = orig
    (wd / ("result_%s.json" % which)).write_text'''
assert old in s
s=s.replace(old,new,1).replace('("board", "plan", "A_s", "B_s")','("board", "plan", "A_s", "B_s", "C_s")')
open(p,'w').write(s)
