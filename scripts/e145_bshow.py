import json
r = json.load(open('runs/builder/e145/bundle_finder.json'))
print(r['rows'], r['pos'], r['boards'])
for k, v in r['baselines'].items(): print(k, v['train'], v['eval'])
for k, v in r['models'].items(): print(k, 'cv', v['train_cv']['prec_at_recall_0.55'], v['train_cv']['ap'], 'ho', v['heldout']['prec_at_recall_0.55'], v['heldout']['ap'], v['heldout']['base_rate'], v['heldout']['bands'], v['heldout_at_train_threshold'])
print(r.get('logistic_top_weights'))
print(r['dev_unclean_counts']['threshold'])
for b, c in r['dev_unclean_counts']['boards'].items(): print(b[:14], c)
