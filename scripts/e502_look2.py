import json
R = 'runs/builder/e492/plans/'
P = json.load(open(R + 'P/1efb10c525127ea8.json'))
O = json.load(open(R + 'O/1efb10c525127ea8.json'))
n = '/Clocks & CRTC/KK0'
for s in P['segments']:
    if s['net'] == n:
        print(s['layer'], s['a'], s['b'])
print([(v['x'], v['y'], v['hop']) for v in P['vias'] if v['net'] == n])
os_ = [s for s in O['segments'] if s['net'] == n]
print(len(os_), os_[0]['a'], os_[0]['b'], os_[1]['a'], os_[1]['b'], os_[-1]['b'])
