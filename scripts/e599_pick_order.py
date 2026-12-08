import json
d = json.load(open('runs/e599/layout_diff.json'))
bv = {r['board']: r['best_variant'] for r in json.load(open('runs/e597loop/record_v_launcher.json'))}
cl = [r for r in d if r.get('record_clean3')]
same = [r['board'] for r in cl if bv[r['board']] == 'state0']
diff = [(r['board'], bv[r['board']]) for r in cl if bv[r['board']] != 'state0']
o = ["# E599 pick order (offline, read from router/search/place_search.py:165-363)", "",
     "Rule: state0 placed+routed first (paired with the first variant: icm4 in v2/v3, spread3 in v4). "
     "state0 complete -> returned, nothing else tried.",
     "Else best value wins (strict; tie -> state0); if none complete, remaining variants run one by one.",
     "Record-clean boards: %d. best_variant = state0: %d -> pipeline pick = record IF state0 routes clean "
     "(it did in the record run)." % (len(cl), len(same)),
     "best_variant != state0: %d -> the record found state0 not complete there; the pipeline's own pick "
     "can differ (noise, order, value fn):" % len(diff), ""]
o += ["- %s: record %s" % (b, v) for b, v in diff]
o += ["", "E599 forces best_variant (+ copper repair), so these rows stand as the record only if the pipeline's "
      "own pick lands on the same variant: NOT verified (needs routes)."]
open('runs/e599/pick_order.md', 'w').write("\n".join(o) + "\n")
print(len(cl), len(same), len(diff))
