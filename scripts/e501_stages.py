import json, os
p = os.environ["TMPDIR"] + "/st.json"
d = json.load(open(p))
d.append({"id": "own_finisher", "label": "Our own search lays the opens left", "kind": "repair",
          "does": "After the last pass, on a board still unclean: lay each open (shortest first) with our two-layer search, then a round on a quarter-pitch grid; keep a wire only if batch KiCad DRC shows 0 new shorts and 0 new errors. Clean boards skipped.",
          "params": {"rounds": 1, "round4": True, "flags": "PCB_OWN_FINISHER=1 PCB_FINISHER_R4=1 PCB_FINISHER_ORDER=after",
                     "time_slice": "12% of the budget, taken off the end of the last pass", "drc_gate": "0 new shorts, 0 new errors"},
          "optional": True, "when": "board has opens after the last pass"})
for s in d:
    if s["id"] == "lastpass":
        s["params"]["ends_early"] = "by 12% of budget for the finisher"
json.dump(d, open(p, "w"))
