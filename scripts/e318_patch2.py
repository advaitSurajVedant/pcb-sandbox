p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
s = s.replace('ROWS_INFO = []\n', 'ROWS_INFO = []\nE318 = SHORT   # ramped rows: 45-degree ramps, smaller margins\n', 1)
s = s.replace('if L0 < 1.5:', 'if L0 < (0.8 if E318 else 1.5):', 1)
s = s.replace('/ 0.35 + 0.1', '/ (1.0 if E318 else 0.35) + 0.1', 1)
s = s.replace('if ue - us < 2 * h + 0.8:', 'if ue - us < 2 * h + (0.2 if E318 else 0.8):', 1)
s = s.replace('lo, hi = us + h + 0.4, ue - h - 0.4', 'mg = 0.1 if E318 else 0.4\n        lo, hi = us + h + mg, ue - h - mg', 1)
open(p, 'w').write(s)
