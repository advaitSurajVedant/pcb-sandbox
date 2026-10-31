import json, os, sys
p = sys.argv[1]
d = json.load(open(p))
d.append({"id": "own_finisher", "label": "Our own search lays the opens left", "kind": "repair",
          "does": "On a board still unclean after the router, lay each open (shortest first) with our two-layer search, keep a wire only if a batch KiCad DRC shows 0 new shorts and 0 new errors, strip the rest; clean boards are skipped.",
          "params": {"rounds": 1, "extra_time_share": 0.5, "flag": "PCB_OWN_FINISHER=1", "drc_gate": "0 new shorts, 0 new errors", "narrow_width": False},
          "optional": True, "when": "board has opens after the router (PCB_OWN_FINISHER=1)"})
json.dump(d, open(p, "w"))
