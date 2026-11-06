import re
p="scripts/window_clip.py"; s=open(p).read()
s=s.replace('''ARM = "obst" if E391''','''OWN = os.environ.get("E401OWN") == "1"   # E401 s3: lifted nets' own copper outside B (within C) is carried as fixed
ARM = "obst" if E391''',1)
s=s.replace('''    C = [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET] if ARM == "obst" else B''','''    C = [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET] if (ARM == "obst" or OWN) else B''',1)
s=s.replace('''    bx = (lambda t: C) if E391 else''','''    bx = (lambda t: C) if (E391 or OWN) else''',1)
s=s.replace("on_edge(x, y, C if E391 else B)","on_edge(x, y, C if (E391 or OWN) else B)",1)
open(p,"w").write(s)
