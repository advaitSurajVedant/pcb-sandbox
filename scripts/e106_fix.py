p="router/e077_ceiling.py"
s=open(p).read()
old='''        vias = {key(v.GetPosition()): v for v in items if t.GetClass() == "PCB_VIA" for v in [v]
                if v.GetClass() == "PCB_VIA"}'''
assert old in s
s=s.replace(old,'''        vias = {key(v.GetPosition()): v for v in items if v.GetClass() == "PCB_VIA"}''')
open(p,"w").write(s)
