p = 'router/core/trunk.py'
s = open(p).read()
i = s.index('    r0["fails"] = [f for f in r0["fails"] if f[0] not in lost')
j = s.index('    w0, v0 = list(w0), list(v0)')
s = s[:i] + s[j:]
open(p, 'w').write(s)
