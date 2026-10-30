"""E233: write the stage map of the via-spot version = v40's stages + one: python3 scripts/e233_stages.py > out.json"""
import json
import subprocess

s = json.loads(subprocess.run(["python3", "tools/lab.py", "version", "stages", "fr-keepout-v40"], capture_output=True, text=True).stdout)
for x in s:
    if x["id"] == "freerouting":
        x.setdefault("params", {})["budget_share"] = 0.6
s.append({
    "id": "via_spot", "label": "Layer-change spots from the model, route again", "kind": "learn",
    "does": "On a board v40 leaves open: give each open its cause (the autopsy's own code); for each via-cause open put the via-spot model's top spot (copper channels zeroed) as a through via in a copy of the input; route the copy again; keep it only if shorts and DRC errors do not rise, no new DRC type appears and opens fall, else v40's board stays.",
    "params": {"model": "E125 viaspot.pt, copper zeroed", "spots_per_open": 1, "reroute_share_of_budget": 0.4, "keep_if": "legal and fewer opens"},
    "optional": True, "when": "board has via-cause opens after v40 (PCB_E233=1)",
})
print(json.dumps(s))
