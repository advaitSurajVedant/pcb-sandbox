import sys, re
short_ = sys.argv[1]
sys.argv = ["x", short_, "100000"]
src = open("scripts/e385_bisect.py").read().split("res = []")[0]
exec(src)
orig = text
i = orig.index("(wiring")
# wiring section: drop wires, keep vias optionally
WIRE = re.compile(r'\(wire\s*\(path[^()]*\)\s*\(net ("[^"]*"|\S+)\)\s*\(type \w+\)\s*\)')
nowire = orig[:i] + WIRE.sub("", orig[i:])
print("wires left", nowire.count("(wire"), "vias", nowire[i:].count("(via "))
text = nowire
print("A no wires, real nets:", start_count(multi))
text = M.single_pin(nowire, set())
print("B no wires, single pin:", start_count([]))
text = orig
print("C wires, only nets w/o wires single:", start_count(multi))
