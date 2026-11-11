s = open('router/e508_launch.py').read()
r = [
    ('E508 same-job run: 4 boards x arms PLAIN, B x seeds 1,2 (16 runs), all started together.',
     'E508 step 4: 5 boards x arms PLAIN, SCOPED (PCB_E508=1) x seeds (default 0), all started together.'),
    ('BOARDS = {"exg": L3.SHORT["exg"], "p8000": L9.SHORT["p8000"], "hex": "4_digit_hex_display_4_digit_display", "logic": "74Logic_SA_ADC_SA-ADC"}',
     'BOARDS = {"exg": L3.SHORT["exg"], "amp": "AmpOne_dev-AmpOne", "think": "ThinkerShield_ThinkerShield", "mppt": L3.SHORT["mppt"], "pwm": L3.SHORT["pwm"]}'),
    ('ARMS = {"plain": {}, "B": {"PCB_E506_MARGIN": "0.005", "PCB_E506_PAD": "1"}}', 'ARMS = {"plain": {}, "scoped": {"PCB_E508": "1"}}'),
    ('ARM_VARS = ("PCB_E506_MARGIN", "PCB_E506_PAD")', 'ARM_VARS = ("PCB_E506_MARGIN", "PCB_E506_PAD", "PCB_E508")'),
    ('DRC_ON = ("exg", "p8000", "hex", "logic")', 'DRC_ON = tuple(BOARDS)'),
    ('runs/builder/e508"', 'runs/builder/e508s4"'),
    ('exp="E508"', 'exp="E508s4"'),
    ('for sd in (1, 2) for k in BOARDS', 'for sd in seeds for k in BOARDS'),
    ('def build(frac, tag, seed):', 'def build(frac, tag, seeds):'),
    ('jobs = build(a.frac, a.tag, a.seed)', 'jobs = build(a.frac, a.tag, [int(x) for x in a.seeds.split(",")])'),
    ('ap.add_argument("--seed", type=int, default=0)', 'ap.add_argument("--seeds", default="0")'),
]
for a, b in r:
    assert a in s, a
    s = s.replace(a, b)
open('router/e508s4_launch.py', 'w').write(s)
