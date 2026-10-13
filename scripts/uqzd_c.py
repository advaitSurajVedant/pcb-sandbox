import json,glob
for f in sorted(glob.glob('scoreboard/reports/*joint-search-v2-place-v2-e7-run*.json')):
    d=json.load(open(f))
    for r in d['rows']:
        if r['board'] in('NavigationThing_NavigationThing','clock_cb2'):
            print(f[-14:-5], r['board'], 'returned', r['returned'], 'trials', str(r['search_trials'])[:150])
    s=d['search']
    print('  returned_counts',s['returned_counts'],'differ',s['state0_boards_that_differ_from_reference'], 'placed_not', str(s['placed_not_the_search_output'])[:100])
    print('  tree', str(d['tree'])[:200]); print('  load', str(d['load'])[:250])
