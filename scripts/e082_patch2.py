p="router/e077_ceiling.py"
s=open(p).read()
s=s.replace("    arms = [int(a) for a in (arg(\"--arms\") or \"0,1,2\").split(\",\")]\n","    ARMS[:] = [int(a) for a in (arg(\"--arms\") or \"0,1,2\").split(\",\")]\n")
s=s.replace("EXTRA = []","ARMS = [0, 1, 2]  # --arms 0,1 skips the arm-2 route\nEXTRA = []",1)
s=s.replace("    if open0:\n        info2","    if open0 and 2 in ARMS:\n        info2")
open(p,"w").write(s)
