import json
raw = json.load(open('runs/builder/e152/s1_raw.json'))
out = {
    'ruling': '(a): evaluator DRC shows 0 clearance errors (<=10) on the pre-margin plan board; the 454/475 were a measuring error',
    'note': 'informational',
    'rules_psl_input': {'netclass_Default_clearance_mm': 0.156, 'min_clearance_mm': 0.0, 'custom_dru': 'none',
                        'source': 'plan15/fr-work/input.kicad_pro (the router work copy; dataset has no .kicad_pro)',
                        'kicad_default_mm': 0.2},
    'clearance_errors': {k: {'plain_kicad_default_0.2': v['plain_clear'], 'evaluator': v['eval_clear']} for k, v in raw.items()},
    'plain_note': 'plain kicad-cli on stage snapshots has no .kicad_pro beside it -> 0.2 default -> 451-454; on routed.kicad_pro (0.156) -> 0',
    'other_evaluator_errors': 'courtyards_overlap 8 (input) on all; hole_to_hole 1 on margin dry boards',
    'pick_key_drc': 'router/fr_keepout/e148_pick.py key(): drc.run(board, rules_from=inp, POLICY) = evaluator style, inp = arm work input with pro; e148_read.py/e148_d1count.py/e151_cls.py use plain kicad-cli (default 0.2 on boards without pro)',
    'consequence': 'margin 0.05 not needed for evaluator legality; E148 pick key already evaluator-style; reads must pass rules_from. Margin dry board: 0 clearance under both. Margin cost: 24 left vs 16-32 earlier (no clear gain).',
}
json.dump(out, open('runs/builder/e152/s1.json', 'w'), indent=1)
