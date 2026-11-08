"""E431: clip a DSN to one net. usage: e431_lone.py in.dsn out.dsn NET [--keep-wiring]
Keeps every pad as an obstacle; drops all other nets and (unless --keep-wiring) the wiring section."""
import re, sys, pathlib
src, out, net = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
t = src.read_text()
i = t.index("(network")
head, rest = t[:i], t[i:]
keep = [m.group(0) for m in re.finditer(r'\n    \(net ("[^"]+"|\S+)\n.*?\n    \)', rest, re.S)
        if m.group(1).strip('"') == net]
cls = ('\n    (class kicad_default "%s"\n      (circuit\n        (use_via "Via[0-1]_770:381_um")\n      )\n'
       '      (rule\n        (width 177.8)\n        (clearance 264)\n      )\n    )' % net)
out.write_text(head + "(network" + "".join(keep) + cls + "\n  )\n)\n")
print("nets kept", len(keep))
