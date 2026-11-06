import re, sys
w = sys.argv[1]
t = open(w + '/c.dsn').read(); log = open(w + '/fr.log').read()
fail = set(re.findall(r'XP(\d+)-1', log.split('could not be routed')[1].split('Auto-routing stage completed')[0]))
img = {}
for m in re.finditer(r'\(image clip:XP(\d+)\s*\(pin (\S+)', t):
    img[m.group(1)] = m.group(2)
pl = {m.group(1): m.group(2) for m in re.finditer(r'\(place XP(\d+) \S+ \S+ (\w+)', t)}
print(len(img), len(pl))
for k in sorted(pl, key=int):
    print(k, img.get(k, '?')[:8], pl[k], 'FAIL' if k in fail else 'ok')
