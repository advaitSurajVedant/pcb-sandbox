import json
o = json.load(open('runs/builder/e160/s1.json'))
c = {b: v for b, v in o.items() if v.get('final') is not None and v['final'][1] == 0}
g = sorted(((v['fr_gap'], b[:20]) for b, v in c.items()), reverse=True)[:4]
print(len(c), g)
o['_summary'] = dict(
    window_clean_max_fr_gap_s=g[0][0],
    PSLab=dict(budget=977, fr_last_fall_s=398.7, fallback_falls_s='903-980',
               plan_need_s='~665 (E155 plan FR ends 665 s; E140 T needed full budget for 51 open)'),
    ch120=dict(budget=707, fr_last_fall_s=480.4, plan_need_s='~485 (E155 import at 485 s)'))
json.dump(o, open('runs/builder/e160/s1.json', 'w'), indent=0)
