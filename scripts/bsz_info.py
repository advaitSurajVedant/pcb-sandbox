"""pcb-bsz: print fr_final / legalize / starved numbers of saved router info.json files (one line per file).
usage: bsz_info.py INFO.json [...]"""
import json
import sys

for p in sys.argv[1:]:
    i = json.load(open(p))
    lg = i.get("legalize")
    lg = {k: v for k, v in lg.items() if k != "spots"} if isinstance(lg, dict) else lg
    print(p.split("suite/")[-1][:40], "fr_final", i.get("fr_final"), "exit", i.get("freerouting_exit"), "legalize", lg,
          "starved", i.get("starved"), "reroute", str(i.get("reroute"))[:120])
