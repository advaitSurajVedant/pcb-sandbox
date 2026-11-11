s = open('router/e506_launch.py').read()
s = s.replace('runs/builder/e506', 'runs/builder/e509').replace('E506', 'E509')
s = s.replace('"""E509 same-job run: 4 boards x 3 arms (PLAIN, A margin 0.005 mm, B margin + scoped pad rings), all started together.',
              '"""E509 same-job run: --boards karabas|aleste x arms plain, layer (bundle class limited to one layer), ctrl (own class, no limit).')
s = s.replace('BOARDS = {"exg": L3.SHORT["exg"], "p8000": L9.SHORT["p8000"], "hex": "4_digit_hex_display_4_digit_display", "logic": "74Logic_SA_ADC_SA-ADC"}',
              'BOARDS = {"karabas": "karabas-nano_karabas-nano-revB", "aleste": "Aleste-520EX_aleste"}')
s = s.replace('ARMS = {"plain": {}, "A": {"PCB_E509_MARGIN": "0.005"}, "B": {"PCB_E509_MARGIN": "0.005", "PCB_E509_PAD": "1"}}', 'ARMS = {"plain": {}, "layer": {"PCB_E509_MODE": "layer"}, "ctrl": {"PCB_E509_MODE": "ctrl"}}')
s = s.replace('ARM_VARS = ("PCB_E509_MARGIN", "PCB_E509_PAD")', 'ARM_VARS = ("PCB_E509", "PCB_E509_MODE")')
s = s.replace('DRC_ON = ("exg", "p8000", "hex", "logic")', 'DRC_ON = ()')
s = s.replace('    env.update(ARMS[arm])\n', '    env.update(ARMS[arm])\n    if arm != "plain":\n        env["PCB_E509"] = str(ROOT / "runs/builder/e509/spec-%s.json" % key)\n')
s = s.replace('return [(k, arm, bud(BOARDS[k]), tag, seed) for k in BOARDS for arm in ARMS]', 'return [(k, arm, bud(BOARDS[k]), tag, seed) for k in ONLY for arm in ARMS]')
s = s.replace('    ap.add_argument("--tag", default="c1")', '    ap.add_argument("--tag", default="c1")\n    ap.add_argument("--boards", default="karabas,aleste")')
s = s.replace('    jobs = build(a.frac, a.tag, a.seed)', '    ONLY = a.boards.split(",")\n    jobs = build(a.frac, a.tag, a.seed)')
open('router/e509_launch.py', 'w').write(s)
