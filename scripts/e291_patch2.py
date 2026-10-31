import subprocess, sys
p = 'scripts/e291_ses_vs_lanes.py'
s = open(p).read()
s = s.replace("""other = []
via_other""", """allw = set()
for m in re.finditer(r"\\(wire \\(path (\\S+) (\\d+)\\s+([^)]*)\\)", dsn):
    v = [round(float(x)) for x in m.group(3).split()]
    t = tuple(zip(v[0::2], v[1::2]))
    allw.add((m.group(1), t)); allw.add((m.group(1), t[::-1]))
other = []
skipped = 0
via_other""")
s = s.replace("""        other.append((w.group(1), float(w.group(2)) / 10, list(zip(v[0::2], v[1::2])), net))""", """        pts = list(zip(v[0::2], v[1::2]))
        if (w.group(1), tuple((round(a), round(b)) for a, b in pts)) in allw:
            skipped += 1  # an input wire echoed back by Freerouting
            continue
        other.append((w.group(1), float(w.group(2)) / 10, pts, net))""")
s = s.replace('"ses_other_paths": len(other),', '"ses_other_paths_new": len(other), "echoed_input_paths": skipped,')
open(p, 'w').write(s)
for st in sys.argv[1:]:
    print(subprocess.run([sys.executable, p, 'runs/builder/e289/full/srambo/all/fr-work', st], capture_output=True, text=True).stdout.strip())
