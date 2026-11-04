import json, sys
p = sys.argv[1]
s = json.load(open(p))
s.insert(2, {"id": "trunks", "label": "Bus trunks as movable wires", "kind": "plan",
             "does": "If E322_TRUNKS names a kept.json (Aleste only so far), the bus trunks of the shared-gap lay go into the Freerouting input as ordinary movable wires; Freerouting may move or rip them.",
             "params": {"E322_TRUNKS": "kept.json", "E329_TRUNK_TYPE": "normal", "PCB_E190": "1"}})
json.dump(s, open(p, "w"))
