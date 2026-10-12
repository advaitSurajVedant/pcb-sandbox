import json

p = "runs/builder/pv2-input-errors/summary.json"
s = json.load(open(p))
s["answers"] = {
    "navigationthing_T1": "eval/metrics.py:205-206: PCB text 'Robotika Brno' (netless, F.Cu) touches pads of 2 nets "
                          "(+5V; Net-(LED11-Pad2)) -> touched[text uuid] holds 2 nets -> bridges = 2-1 = 1. The items are "
                          "clearance (actual 0), no shorting_items entry; all 3 pairs PLACER-MADE (LED11/LED12 pads on the fixed text).",
    "clock_cb2_T1_0_P0_ok": "metrics.py:204-206: each of its 5 shorting_items pairs is a net pad against a netless item "
                            "(segment of C7) touching 1 net, so len(s)-1 = 0; P0_ok because eval/placement.py:371-382,422-423 "
                            "turn only courtyards_overlap items (plus outline/keep-out/parse diffs) into P0 reasons.",
    "human_placed_DRC_clock_cb2_errors": 0,
    "p0_still_in_routed_boards_run2": {
        "LED_port-status_LED_port-status": "16 solder_mask_bridge",
        "NavigationThing_NavigationThing": "3 clearance + 3 solder_mask_bridge",
        "ThinkerShield_ThinkerShield": "2 copper_edge_clearance",
        "WeatherSpot_Weather_station_unit": "3 copper_edge_clearance",
        "clock_cb2": "5 shorting_items + 4 hole_clearance + 5 solder_mask_bridge"},
    "note": "all classes PLACER-MADE (human-placed DRC has no matching item); the 4 boards whose only errors are p0 "
            "errors have T2 .6, .956, .96, .926, so a placer fix alone would not make them clean; unclean boards "
            "with T2=1 in run 2: none (0 of 20); 5 of 20 unclean boards carry p0 errors (run 1: 5 of 19)."}
json.dump(s, open(p, "w"), indent=1)
