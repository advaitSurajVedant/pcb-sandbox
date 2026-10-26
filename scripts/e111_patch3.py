p='router/bundle_finish/finish.py'
s=open(p).read()
s=s.replace("    out.update(after_unconn=cu,","    from .shift import STATS as _SS\n    out.update(shift_vias=dict(_SS), after_unconn=cu,",1)
open(p,'w').write(s)
