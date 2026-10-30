p = 'router/fr_keepout/neck_walled.py'
s = open(p).read()
old = s[s.index("        for lay in copper:"):s.index("            near = ")]
new = '''        if any(l.startswith("*") for l in p.layers):   # through-hole: a pin with a hole, not a fine-pitch SMD exit
            continue
        for lay in [l for l in p.layers if not re.search(r"Paste|Mask|Silk|Adhes|Crt|Fab|Edge|User", l)]:
'''
s = s.replace(old, new)
open(p, 'w').write(s)
