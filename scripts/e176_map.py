import json, os
t = os.environ['TMPDIR']
d = json.load(open(t + '/s.json'))
d[0]['params'] = dict(d[0].get('params') or {}, rules_fallback='Referee rules dir if no .kicad_pro beside the input (E176)')
d.append(dict(id='plan-route', label='Second route: via-free plan path', kind='route',
  does='If v40 leaves opens and time is left (6 s per connection in all), plan wires and vias with the pad mask margin, take back 15%, run the v40 Freerouting pipeline on that board, with the same board rules as the first route.',
  params={'budget': 'total 2x v40 budget', 'min_left_s': 150, 'rules': 'same rules files as v40 route'}))
d.append(dict(id='pick', label='Pick by the scorer order', kind='check',
  does='Scores both routes with the Referee scorer after pours (shorts, then open connections with illegal copper counted open, then rule errors) and keeps the lower; v40 route kept on a tie.',
  params={'order': 'shorts,opens,errors', 'scorer': 'eval.metrics.tiers'}))
json.dump(d, open(t + '/s2.json', 'w'))
