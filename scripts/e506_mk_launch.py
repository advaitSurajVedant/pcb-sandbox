src = open('router/e436_control_launch.py').read()
i = src.index('FLAGS = L9.FLAGS')
head = '''"""E506 same-job run: 4 boards x 3 arms (PLAIN, A margin 0.005 mm, B margin + scoped pad rings), all started together.
v67 settings (v63 env + PCB_NECK_WALLED=scoped); arms differ only by PCB_E506_MARGIN / PCB_E506_PAD.
usage: tools/gpu-run e506 uv run python router/e506_launch.py [--frac 1.0] [--tag c1] [--dry]
Rows: runs/builder/e506/<tag>/rows.jsonl (opens, classes, vias, DRC errors, shorts)."""
import argparse, json, os, re, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e429_launch as L9, e413_launch as L3

'''
body = src[i:]
body = body.replace('BOARDS = {"p8000": L9.SHORT["p8000"], "ch120": "kitspace_120-channel-test-board", "exg": L3.SHORT["exg"]}',
 'BOARDS = {"exg": L3.SHORT["exg"], "p8000": L9.SHORT["p8000"], "hex": "4_digit_hex_display_4_digit_display", "logic": "74Logic_SA_ADC_SA-ADC"}')
import re
body = re.sub(r'ARMS = \{.*?\}\n', 'ARMS = {"plain": {}, "A": {"PCB_E506_MARGIN": "0.005"}, "B": {"PCB_E506_MARGIN": "0.005", "PCB_E506_PAD": "1"}}\n', body, 1)
body = body.replace('ARM_VARS = ("PCB_POUR_GUARD", "E432_FLOOR", "PCB_NECK_WALLED")', 'ARM_VARS = ("PCB_E506_MARGIN", "PCB_E506_PAD")')
body = body.replace('DRC_ON = ("ch120", "exg")', 'DRC_ON = ("exg", "p8000", "hex", "logic")')
body = body.replace('''    if arm == "arm":
        env[ARMS[key][0]] = ARMS[key][1]''', '''    env["PCB_NECK_WALLED"] = "scoped"
    env.update(ARMS[arm])''')
body = body.replace('("PCB_E190", "PCB_E329", "PCB_STAGES") + ARM_VARS', '("PCB_E190", "PCB_E329", "PCB_STAGES", "PCB_NECK_WALLED") + ARM_VARS')
body = body.replace('"runs/builder/e436"', '"runs/builder/e506"').replace('exp="E436"', 'exp="E506"')
body = body.replace('for k in ("p8000", "ch120", "exg") for arm in ("plain", "arm")]', 'for k in BOARDS for arm in ARMS]')
body = body.replace('ap.add_argument("--tag", default="c1")', 'ap.add_argument("--tag", default="c1")')
open('router/e506_launch.py', 'w').write(head + body)
