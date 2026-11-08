import json
r = json.load(open('runs/builder/e446/rows.json'))['rows']
out = []
for b in ('Aleste', 'karabas-nano'):
    x = [q for q in r if q['board'] == b and q['part'] == 'b']
    n = len(x)
    one = sum(q['gaps'] <= max(1, q['trunks'] // 2) for q in x)
    each = sum(q['gaps'] >= q['trunks'] for q in x)
    out.append('%s: (ribbon,part) pairs %d; gaps <= half the trunks: %d; gaps == trunks (one gap per wire): %d' % (b, n, one, each))
a = [q for q in json.load(open('runs/builder/e446/rows.json'))['rows'] if q['part'] == 'a']
import statistics
for b in ('Aleste', 'karabas-nano'):
    d = [q['dmin'] for q in a if q['board'] == b and q['cat'] == 'other_far']
    out.append('%s other_far: median nearest-copper distance %.0f mm' % (b, statistics.median(d)))
open('runs/builder/e446/s1.md', 'a').write('\nCheck of (b): ' + ' | '.join(out[:2]) + '\nother_far = our net has no gap crossing within 8 mm and its nearest copper is over 8 mm away: ' + ' | '.join(out[2:]) + '\n')
print('\n'.join(out))
