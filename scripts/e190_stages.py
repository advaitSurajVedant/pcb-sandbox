import json, sys
d = json.load(open(sys.argv[1]))
d.append({
    "id": "lastpass",
    "label": "Last pass: add back free-path connections",
    "kind": "repair",
    "does": "After all clean-up and pours, lays each still-open connection alone with the grid search on the final copper and keeps it only if shorts and DRC errors do not rise and opens fall.",
    "params": {"env": "PCB_E190=1", "reserve_s": "min(600, 6% of budget) taken from the power pour", "unit": "one connection per gate"},
    "loop": {"back_to": "lastpass", "over": "open connections", "until": "a full sweep adds none or its time slice ends", "max": 1},
})
json.dump(d, open(sys.argv[1], "w"))
