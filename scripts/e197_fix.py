p="router/escape/e197_stubs.py"
s=open(p).read()
s=s.replace("e.x / MM + d[0] * via_pitch, e.y / MM + d[1] * via_pitch","e.x / MM + d[0] * via_pitch / MM, e.y / MM + d[1] * via_pitch / MM")
s=s.replace("via_pitch * MM - 1","via_pitch - 1")
open(p,"w").write(s)
