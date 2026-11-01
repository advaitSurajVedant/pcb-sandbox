import re
p="router/search/learned_pick.py"
s=open(p).read()
s=s.replace("""        b = wd / best / "routed.kicad_pcb"
        ps._copy(b, out)""","""        # E300: write the picked PLACEMENT (input copper as given), never the routed trial board
        ps._copy(dict(pool)[int(best)], out)""")
open(p,"w").write(s)
