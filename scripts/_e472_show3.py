import json, sys
d = json.load(open(sys.argv[1] + '/s1.json'))
s = d['summary']
print({k: s[k] for k in ('own_clash_pairs', 'pad_hit_mm', 'pad_hit_lane_mm', 'unlaid', 'fit_whole', 'ribbon_mm')}, 'sbs', d['sbs_sum_ours'])
for b in d['bundles']:
    print(b['bundle'], b['n'], b.get('layer'), b.get('ribbon_mm'), 'tight', b.get('tight'))
