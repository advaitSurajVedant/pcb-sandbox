p = 'router/bundle_finish/blocked.py'
s = open(p).read()
s = s.replace('NOCUT = bool(', 'VIAS = bool(os.environ.get("BUNDLE_VIAS"))   # E107: other nets\' vias are hard walls (pad radius + clearance)\nNOCUT = bool(', 1)
s = s.replace('tgt = hard if it[0] == "pad" else soft', 'tgt = hard if (it[0] == "pad" or (VIAS and it[0] == "via")) else soft')
s = s.replace('if sign > 0 and it[0] != "pad":', 'if sign > 0 and tgt is soft:')
open(p, 'w').write(s)
p = 'scripts/e101_run3.sh'
s = open(p).read()
if 'BUNDLE_VIAS' not in s:
    s = s.replace('printf', '[ "$5" = 1 ] && export BUNDLE_VIAS=1\nprintf', 1)
open(p, 'w').write(s)
