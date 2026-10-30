p='router/core/spine.py'
s=open(p).read()
s=s.replace("""            if kk == "leg-leg":
                owner = None
            elif kk == "leg-spine":""","""            if kk == "leg-leg" and E248:
                owner = ga if same else (ga if order.index(ga) > order.index(gb) else gb)
            elif kk == "leg-leg":
                owner = None
            elif kk == "leg-spine":""",1)
s=s.replace("""                        owner = gk_ if kd_ == "spine" else None
                        kk = kind_""","""                        owner = gk_
                        kk = kind_""",1)
s=s.replace("""    for rnd in range(6):
        cnt, rows = plan_conflicts(bd, order)""","""    for rnd in range(int(os.environ.get("E248_ROUNDS", "6"))):
        cnt, rows = plan_conflicts(bd, order)""",1)
s=s.replace("rnd == 5 or (len(hist)","rnd == int(os.environ.get(\"E248_ROUNDS\", \"6\")) - 1 or (len(hist)",1)
open(p,'w').write(s)
