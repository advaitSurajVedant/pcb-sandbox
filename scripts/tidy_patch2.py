p="router/tidy/straighten.py"
s=open(p).read()
s=s.replace('''def seg_text(a, b, w, layer, net) -> str:
''','''def _f(x: float) -> str:
    return f"{x:.6f}".rstrip("0").rstrip(".")


def seg_text(a, b, w, layer, net) -> str:
''')
s=s.replace("(start {a[0]:.6g} {a[1]:.6g})","(start {_f(a[0])} {_f(a[1])})").replace("(end {b[0]:.6g} {b[1]:.6g})","(end {_f(b[0])} {_f(b[1])})")
s=s.replace("m = (p[0] + t * d1[0], p[1] + t * d1[1])","m = (round(p[0] + t * d1[0], 4), round(p[1] + t * d1[1], 4))")
open(p,"w").write(s)
