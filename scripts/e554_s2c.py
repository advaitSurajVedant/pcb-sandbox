import json
d=json.load(open('data/boards/pcbench__pwm-2420-lus_pwm-2420-lus/input.kicad_pro'))
ns=d['net_settings']
for c in ns['classes']: print(c['name'],c.get('track_width'),c.get('clearance'))
print(ns.get('netclass_patterns') or ns.get('netclass_assignments'))
print(d['board']['design_settings']['rules'].get('min_clearance'),d['board']['design_settings']['rules'].get('min_track_width'))
