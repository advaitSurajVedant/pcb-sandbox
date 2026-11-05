p = 'router/fr_keepout/__main__.py'
s = open(p).read()
s = s.replace('    text2, st = e142_layers.apply(text, plan)\n',
              '    text2, st = e142_layers.apply(text, plan)\n    reroute.LAYER_PLAN = dict(plan)  # E362: later passes (p2-*.dsn) get the same hold\n', 1)
s = s.replace('    if os.environ.get("PCB_LAYER_PLAN") == "1":  # E142',
              '    reroute.LAYER_PLAN = None\n    if os.environ.get("PCB_LAYER_PLAN") == "1":  # E142', 1)
open(p, 'w').write(s)
