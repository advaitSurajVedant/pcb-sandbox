import json

p = "runs/builder/e082/stages.json"
s = json.load(open(p))
for st in s:
    if st["id"] == "rules":
        st["label"] = "Write the board's own rules into the Freerouting input"
        st["does"] = ("Patch the DSN: netless copper as keepouts, widths/clearances clamped to the board minima, plus "
                      "(E082) pad-local clearance rings for netless pads, legal via padstacks (drill rounded up, "
                      "diameter >= drill + 2 x annular) and the board outline pulled in to the copper-to-edge clearance.")
        st["params"] = {**st.get("params", {}), "pad_local_clearance": True, "legal_via_padstacks": True,
                        "boundary_edge_clearance": True}
json.dump(s, open(p, "w"), indent=1)
print([x["id"] for x in s])
