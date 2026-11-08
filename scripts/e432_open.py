"""E432: opens/classes/vias per board via autopsy. usage: e432_open.py <routed> <input>..."""
import importlib.util, sys, re
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
a = sys.argv[1:]
for i in range(0, len(a), 2):
    r = m.autopsy(a[i], a[i + 1])
    print(a[i].split("/")[-2][:14], r["connections"], "opens", r["opens"], r["classes"], "vias", r["vias"]["ours"])
