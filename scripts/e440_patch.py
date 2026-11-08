p='scripts/e440_compare.py'
t=open(p).read()
t=t.replace(r"""\(width ([\d.]+)\)\s+\(layer""",r"""\(width ([\d.]+)\)\s+(?:\(locked yes\)\s+)?\(layer""")
t=t.replace(r"""\(size ([\d.]+)\)[^)]*\)\s+(?:\(drill [\d.]+\)\s+)?\(layers[^)]*\)\s+(?:\(\w+ \w+\)\s+)*""",r"""\(size ([\d.]+)\)\s+(?:\(drill [\d.]+\)\s+)?(?:\(locked yes\)\s+)?\(layers[^)]*\)\s+(?:\(\w+ \w+\)\s+)*""")
open(p,'w').write(t)
