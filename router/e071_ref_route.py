"""E071 step 1 part B: route the designers' placements (reference) of the 16 unclean place-v2 boards with the bar
run's router (pin37, 300 s). Wraps eval.place_suite (source reference). Informational.
Output: runs/eval/e071-refroute/place-v2-rs2/rows.jsonl; summary runs/builder/e071/refroute.json."""
import json, subprocess, sys
from pathlib import Path

BAR = Path('runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/place-v2-rs2')
OUT = Path('runs/builder/e071'); OUT.mkdir(parents=True, exist_ok=True)
meta = json.load(open(BAR / 'meta.json'))
pin = meta['key']['inner_router']
(OUT / 'pin37.json').write_text(json.dumps(pin, indent=1))
cross = json.load(open('runs/builder/e070/crossings.json'))
boards = sorted(k for k, v in cross.items() if 'clean' in v and not v['clean'])
(OUT / 'boards16.json').write_text(json.dumps(boards))
cmd = ['uv', 'run', 'python', '-m', 'eval.place_suite', 'e071-refroute', '--source', 'reference',
       '--manifest', 'eval/suites/rs/place-v2-rs2/place-v2-rs2.json', '--pin-spec', str(OUT / 'pin37.json'),
       '--boards', ','.join(boards), '--jobs', '4']
if '--dry' in sys.argv:
    print(' '.join(cmd)); sys.exit(0)
subprocess.run(cmd, check=False)
rows = [json.loads(l) for l in open('runs/eval/e071-refroute/place-v2-rs2/rows.jsonl')]
res = {}
for r in rows:
    t = r.get('tiers') or {}
    d = t.get('detail') or {}
    res[r['board']] = dict(clean=bool(t.get('clean_pass')), shorts=t.get('T1_shorts'), t2=t.get('T2_legal_completion'),
                           drc=t.get('T3_drc_errors'), opens=(d.get('required_joins') or {}).get('all', 0) -
                           (d.get('required_joins') or {}).get('made', 0), p0=r.get('P0_ok'))
json.dump(res, open(OUT / 'refroute.json', 'w'), indent=1)
print(json.dumps(dict(n=len(res), clean=sum(v['clean'] for v in res.values()))))
