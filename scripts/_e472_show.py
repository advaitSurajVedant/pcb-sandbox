import json
d = json.load(open('runs/builder/e472/s1.json'))
s = d['summary']
print({k: s[k] for k in ('own_clash_pairs', 'pad_hit_mm', 'pad_hit_lane_mm', 'pad_hit_fan_mm', 'fit_whole', 'fit_fan_only', 'vias', 'unlaid', 'ribbon_mm')})
print('sbs_sum', d['sbs_sum_ours'], 'ends', d['end_points'], 'lanes_ok', d['lanes_both_ends_ok'], '/', d['lanes'])
for b in d['bundles']:
    print(b['bundle'], b['n'], b.get('layer'), b.get('ribbon_mm'), b.get('end_a'), b.get('t_a'), b.get('end_b'), b.get('t_b'), 'tight', b.get('tight'))
