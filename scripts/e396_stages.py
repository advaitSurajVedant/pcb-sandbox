import json, sys
s = json.load(open(sys.argv[1]))
for st in s:
    if st["id"] == "trunks":
        st["does"] = ("Looks up this board's bus plan in data/trunks and hands its segments to Freerouting as movable wires; "
                      "then snaps each wire end exactly onto its pad centre (wires that end on a pad without their layer are dropped) "
                      "and adds a staggered fan-out stub with a via beside a pad row where a via fits. Boards with no plan skip this.")
        st["params"].update({"PCB_E394": "1", "PCB_E394_FANOUT": "1", "entry": "router.fr_keepout.v64 (sets all switches)"})
json.dump(s, open(sys.argv[2], "w"))
