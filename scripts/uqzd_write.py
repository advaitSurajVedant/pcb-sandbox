import json
p2 = json.load(open('runs/builder/pcb-uqzd/point2.json'))
p13 = json.load(open('runs/builder/pcb-uqzd/point1_3.json'))
nav = 'NavigationThing_NavigationThing'
table = {
    'word': 'INHERITED-ONE-SWITCH',
    'T1_board': nav,
    'table_A': {
        'boards_with_T1_above_0': {'joint-search-v2 r1,r2,r3 and placement-v4 r1,r2,r3': [nav]},
        'T1': 1, 'returned_state': 'v4-spread2 (state 0) in all 3 runs, 4 trials each',
        'kind': 'netless bridge (T1 rule eval/metrics.py count_shorts, netless_bridges): no shorting_items entry; '
                'KiCad reports 3 clearance (actual 0) + 3 solder_mask_bridge between the board PCB text '
                '"Robotika Brno" on F.Cu (netless, board-level, fixed) and pads LED11 pad1 [+5V], LED11 pad2 '
                '[Net-(LED11-Pad2)], LED12 pad1 [+5V]: one netless item touching 2 nets = 1 short',
        'free_parts_whose_pads_lie_on_it': ['LED11', 'LED12'],
        'drc_types': p13[nav + '|joint-search-v2-place-v2-e7-r1']['types'],
    },
    'point2_same_placement': p2,
    'table_B_clock_cb2': {
        'T1': 0, 'returned_state': 'v4-spread2 in r1, r2, r3 (trials 4)',
        'drc_types': {k.split('|')[1]: v['types'] for k, v in p13.items() if k.startswith('clock_cb2')},
        'five_netless_contact_items_present': True,
        'items': 'shorting_items x5: PTH pad 1 [PROG_VCC] of R4 vs Segment [<no net>] of C7 on F.Cu '
                 '(same in the 3 search runs and placement-v4 r1)',
        'T3_in_report': 15,
    },
    'point4_switch': {
        'reaches_search_as_it_stands': False,
        'why': 'place_search.place_with builds the placer command from fixed flags (--budget-s --channel --spread) '
               'plus per-trial extra (icm4: --ic-margin 4); no --copper-contact anywhere; the search CLI has no flag',
        'smallest_change': 'router/search/place_search.py: a module flag COPPER_CONTACT (default False), place_with '
                           'appends "--copper-contact" to cmd when set, main() gets --copper-contact action=store_true '
                           'that sets it; about 5 lines; then router/candidates/joint-search.json version 3 command '
                           'gets "--copper-contact". DESCRIBED, NOT MADE.',
        'under_router_place_changes': False,
        'placer_code_path': 'router/place/placer.py last changed at 38c2535 (placement-v6 commit): unchanged',
        'caveat': 'with the flag every trial (icm4, spread0, spread3) also gets it; placement-v6 was only measured '
                  'with the v4 command (spread 2, no --ic-margin), so icm4 + --copper-contact is untested',
    },
    'point5_placement_v6': {
        'source': 'runs/builder/placement-v6/table.md, README.md (pcb-3cxy)',
        'NavigationThing': 'before routing: clearance 3 -> 0, solder_mask_bridge 3 -> 0 (switch off -> on); '
                           'netless entries 14 -> 14, total DRC 191 -> 184; routed T2 .9556 -> .9889, T1 1 -> 0',
        'clock_cb2': 'shorting_items 5 -> 0, hole_clearance 4 -> 0, solder_mask_bridge 5 -> 0; '
                     'netless entries 16 -> 2, total 410 -> 393; routed T2 .9912, T1 0',
        'missing_file': None,
    },
}
json.dump(table, open('runs/builder/pcb-uqzd/table.json', 'w'), indent=1)
card = {
    'run_id': '2026-10-13-builder-uqzd-01', 'role': 'builder', 'task': 'pcb-uqzd',
    'hypothesis': 'the T1 board of the search runs on place-v2 is placement-v4\'s pad-on-netless-copper contact, '
                  'and one default-off switch outside router/place/ passes --copper-contact to the search',
    'commit': '0d241d0', 'config': {'measure': 'stored files only, no routing, no DRC'},
    'dataset': 'place-v2 reports and stored boards (runs/eval/*)', 'seeds': [],
    'budget': {'wall_s': 0, 'gpu_h': 0}, 'used': {'wall_s': 60, 'gpu_h': 0},
    'outputs': ['runs/builder/pcb-uqzd/table.json', 'scripts/uqzd_f.py', 'scripts/uqzd_g.py'],
    'informational_metrics': {'word': 'INHERITED-ONE-SWITCH', 'T1_board': nav, 'placement_differ_footprints': 0},
    'status': 'done'}
json.dump(card, open('registry/runs/2026-10-13-builder-uqzd-01.json', 'w'), indent=1)
print('ok')
