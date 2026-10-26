import json, re
B = "/home/advait/pcb-sandbox/runs/builder/e128/"
rows = []
for l in open(B + "routed.kicad_pcb.txt"):
    m = re.match(r"\s+free\s+(\S+)\s+(\S+) mm\s+at (\[[^\]]*\])", l)
    if m:
        rows.append({"net": m.group(1), "at": m.group(3), "class": "a",
                     "stage": "open since FR pass 1; never routed by FR p1/p2-0/p2-1"})
n = 31
out = {
    "board": "120-channel, bus-vias-v1 screen s0 (41 opens: free 31, via 6, wires 4)",
    "free_opens": n, "listed": len(rows),
    "class_counts": {"a_FR_never_routed": n, "b_removed_later": 0, "c_bus_handoff": 0},
    "note": "core_stage opens 167 = FR input 167 (candidate.log: bus drew 0 groups, dropped_clear 30, dropped_stub 61, 91 ribbon conns). Free opens at end that were already open in p2-out-1: 27 of the 29 parsed (parser missed 2 lines); none were routed then removed.",
    "fr_stop": {
        "pass1": "167 unrouted -> 53 at pass 1, best 48 at pass 7; stopped after 18 passes by 'no best-score gain >0.5 since pass #8' (plateau, not the clock; 197 s); unrouted flat 48-62 over passes; optimizer made it 56",
        "p2-0": "6 passes, 121 s, 48 -> 46, flat",
        "p2-1": "3 passes, 51 s, ended with timeout, 46 -> 43"},
    "stage_table": {
        "core_stage": {"opens": 167, "free": 167},
        "fr_pass1_out": {"opens": 48},
        "p2-out-0": {"opens": 46, "free": 34, "via": 8, "wires": 4},
        "p2-out-1": {"opens": 43, "free": 31, "via": 8, "wires": 4},
        "routed": {"opens": 41, "free": 31, "via": 6, "wires": 4}},
    "connections": rows}
json.dump(out, open(B + "free120.json", "w"), indent=1)
print(n, len(rows))
