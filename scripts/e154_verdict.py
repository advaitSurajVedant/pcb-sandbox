import json
ref = {'PSLab': 63, '120-channel': 61, 'karabas-nano': 19, 'Aleste': 92, 'ExG': 22}
# key = [?, opens(legal copper only), drc errors, ?] from runs/e143/e148/*/e148.json
arms = {
    'PSLab': dict(v40=(146, 8), plan=(127, 519), pick='plan15', wall=878, budget=897),
    '120-channel': dict(v40=(71, 0), plan=(44, 7), pick='plan15', wall=636, budget=657),
    'karabas-nano': dict(v40=(43, 200), plan=(107, 201), pick='v40', wall=1716, budget=1737),
    'Aleste': dict(v40=(184, 20), plan=(293, 34), pick='v40', wall=4822, budget=4836),
    'ExG': dict(v40=(12, 0), plan=(35, 3), pick='v40', wall=994, budget=1029),
}
out = {}
for b, a in arms.items():
    picked = a['plan'] if a['pick'] == 'plan15' else a['v40']
    out[b] = dict(a, ref_v40=ref[b], picked_opens=picked[0], vs_ref_pct=round(100 * (picked[0] - ref[b]) / ref[b]),
                  in_budget=a['wall'] <= a['budget'])
out['verdict'] = ('STOP: Aleste (184 vs 92), karabas (43 vs 19) >10% worse than Router v40; PSLab picked plan arm has '
                  '519 clearance errors, its legal arm (v40) has 146 opens vs 63; only 120-channel passes (44 vs 61, -28%). '
                  'In-arm v40 under half budget is much worse than full-budget v40: two routes do not fit one budget.')
json.dump(out, open('runs/builder/e148/s7.json', 'w'), indent=1)
for b in arms:
    print(b, out[b]['picked_opens'], out[b]['ref_v40'], out[b]['vs_ref_pct'], out[b]['in_budget'])
