import json, sys
base = 'runs/eval/fr-keepout@v34-e9-r%d/dev-v2-rs/'
want = ['kitspace_dropbot', 'mppt', 'pwm-2420', 'kitspace_PSLab', 'kitspace_120', 'karabas', 'Horticulture', 'Balthazar', 'OpenHardware', 'P8000']
for i in (1, 2, 3):
    for l in open(base % i + 'results.jsonl'):
        x = json.loads(l)
        if not any(w in x['board'] for w in want):
            continue
        c = x['candidate_info']
        rr = c.get('reroute', {})
        fb = c.get('fallback') or c.get('grid_fallback') or {}
        print(i, x['board'][9:30], 'fr', c.get('fr_final'), 'rer', rr.get('before'), rr.get('after'), rr.get('s'), 'nr', len(rr.get('rounds', [])),
              'fb', {k: v for k, v in fb.items() if not isinstance(v, (list, dict))}, 'ru', len((c.get('fr_ripup') or {}).get('attempts', [])))
if len(sys.argv) > 1:
    for l in open(base % 1 + 'results.jsonl'):
        x = json.loads(l)
        if 'mppt' in x['board']:
            print(sorted(x['candidate_info'].keys()))
