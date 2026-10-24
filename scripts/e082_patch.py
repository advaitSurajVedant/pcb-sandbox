p="router/e077_ceiling.py"
s=open(p).read()
s=s.replace('''"--retry-left"]  # = router''','''"--retry-left"]  # = router''')
s=s.replace('''str(int(budget)), "0"] + V40,''','''str(int(budget)), "0"] + V40 + EXTRA,''')
s=s.replace('''NM = 1e6\n''','''NM = 1e6\nEXTRA = []  # --extra-flags "--board-rules" appends router flags (E082: Router v48); default unchanged\n''',1)
s=s.replace('''    rerun0 = "--rerun0" in sys.argv\n''','''    rerun0 = "--rerun0" in sys.argv\n    EXTRA.extend((arg("--extra-flags") or "").split())\n    arms = [int(a) for a in (arg("--arms") or "0,1,2").split(",")]\n''',1)
open(p,"w").write(s)
