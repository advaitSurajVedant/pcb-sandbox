import json, os, re, sys
sys.path.insert(0, os.getcwd())
from eval import kicad_py
from router.fr_keepout import netorder, staged
out = "runs/builder/e095"
print(kicad_py.run("export-dsn", f"{out}/power.kicad_pcb", f"{out}/power.dsn"))
t = open(f"{out}/power.dsn").read()
power = set(json.load(open("runs/builder/e094/pw.json")))
i = t.find("(wiring")
w = t[i:]
print("wiring chars", len(w), "wires", w.count("(wire"), "vias", w.count("(via"), "types", set(re.findall(r"\(type (\w+)\)", w)))
n0 = t.find("(network"); c0 = t.find("(class", n0)
names = {nm for _, _, nm in netorder._blocks(t, n0, c0)}
sig = names - power
t2 = staged.only_nets(t, sig)
t2 = re.sub(r"\(type (route|protect)\)", "(type fix)", t2)
open(f"{out}/sig.dsn", "w").write(t2)
print("nets", len(names), "sig", len(sig), "wires kept", t2.count("(wire"))
