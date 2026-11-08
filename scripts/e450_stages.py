import json, sys
s = json.load(open(sys.argv[1]))
new = {"id": "blocks", "label": "Block wires first, one layer per block", "kind": "plan",
       "does": "Routes each block's own nets first on a single signal layer (budget share = in-block share of connections), so crossing nets keep the other layer and via room; Freerouting then gets the rest.",
       "params": {"PCB_E428": "1", "PCB_E450": "1", "PCB_E428_SHARE": "in-block share of connections, floor 0.05"}}
i = [x["id"] for x in s].index("trunks") + 1
s.insert(i, new)
json.dump(s, open(sys.argv[2], "w"), indent=1)
