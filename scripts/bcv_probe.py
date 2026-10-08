"""Probe: DSN export of a routed board; count wires and types. Usage: bcv_probe.py <routed.kicad_pcb> <out.dsn>"""
import re
import sys

from eval import kicad_py

kicad_py.run("export-dsn", sys.argv[1], sys.argv[2])
t = open(sys.argv[2]).read()
print("wires", t.count("(wire"), "vias", len(re.findall(r"\(via ", t)), "wiring", "(wiring" in t)
print(sorted(set(re.findall(r"\(type (\w+)\)", t))))
i = t.find("(wire")
print(t[i:i + 300].replace("\n", " "))
