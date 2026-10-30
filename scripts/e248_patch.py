p='router/core/spine.py'
s=open(p).read()
s=s.replace("""        fixable = sum(v for k_, v in cnt.items() if k_ != "leg-leg")""","""        fixable = sum(1 for r in rows if r[0] is not None) if E248 else sum(v for k_, v in cnt.items() if k_ != "leg-leg")""",1)
s=s.replace("""    if os.environ.get("PCB_E246_LEGAL") != "1":
        return""","""    if os.environ.get("PCB_E246_LEGAL") != "1" and not E248:
        return""",1)
s=s.replace("""    A = P._autopsy()
    b = A.parse_board(Path(inp))""","""    A = P._autopsy()
    b = A.parse_board(Path(inp))
    if E248:
        load_padinfo(inp)""",1)
open(p,'w').write(s)
