"""Print the block_first info and stage-1 log tails of the 3 finished e428 boards."""
import json, re
from pathlib import Path
W = Path('runs/builder/e428/s2/work')
for n in ('kitspace_120-channel-test-board', 'P8000_WDC_Emulator_P8000_WDC_Emulator', 'kitspace_PSLab'):
    d = W / (n + '-on')
    for l in (d / 'log.txt').read_text(errors='replace').splitlines():
        if l.startswith('{"router"'):
            try:
                j = json.loads(l)
                print(n[:14], 'info keys', [k for k in j][:30], 'bf', json.dumps(j.get('block_first'))[:300])
            except Exception as e:
                print(n[:14], 'info parse fail', str(e)[:60], re.findall(r'"block_first".{0,300}', l)[:1])
    s = d / 'fr-work' / 'freerouting-stage1.log'
    t = s.read_text(errors='replace').splitlines() if s.exists() else []
    print(n[:14], 'stage1 log lines', len(t), [x[:150] for x in t[-3:]])
