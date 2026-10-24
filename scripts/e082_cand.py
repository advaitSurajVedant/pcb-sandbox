import json

p = "router/candidates/fr-keepout.json"
c = json.load(open(p))
c["command"].append("--board-rules")
c["version"] = 48
c["note"] = ("v48 (pcb-oy69, E082): v47 plus --board-rules: the DSN carries the board's own rules (pad-local clearance "
             "keepouts for netless pads, legal via padstacks with drill rounded up and annular >= minimum, board outline "
             "pulled in to the copper-to-edge clearance). Freerouting settings unchanged. Older notes: " + c["note"])
json.dump(c, open(p, "w"))
print(c["version"], c["command"][-3:])
