import json
rows = json.load(open('runs/builder/pcb-bcw0/step5_sum.json'))
for r in rows:
    if r['board'].startswith('Horti'):
        r['would_be_clean_if_zones_ok'] = False
        r['note'] = 'no opens; 2 counted errors before and after, not a pour case'
    if r['board'].startswith('OpenHard'):
        r['note'] = 'no power-net open closed'
out = {
    "task": "pcb-bcw0 step 5 part 1", "informational": True, "boards": rows,
    "best_case_clean_boards": ["mppt-2420 (large)"],
    "best_case_note": "1 large board (+3V3, one pour on Top), only if the scorer accepts an added zone: eval/integrity flags a zone the starter lacks as 'added in routed' (T0 false). Under the current scorer the best case is 0.",
    "gain_bar": "2 more clean boards or 1 more large board",
    "bar_reached_on_paper": True, "bar_reached_under_current_integrity": False,
    "other": "pwm-2420: 5 opens stay (Top/Bottom pours close none, other nets' wires cut them); poncho closed 1 of 2 (net on a class, power test crude); hm-mod GND: pours add 1 error",
    "starters_with_a_zone_line": "8 of 64 dev-v2 starters have '(zone' (rule areas included)",
    "layer_note": "mppt: the starter-named layer 3V3 closed nothing; Top closed the open",
}
json.dump(out, open('runs/builder/pcb-bcw0/step5.json', 'w'), indent=1)
