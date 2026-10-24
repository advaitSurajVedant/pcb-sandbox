"""E071 step 1 part B: route the designers' placements (reference) of the 16 unclean place-v2 boards with the bar
run's router (pin37, 300 s). Wraps eval.place_suite (source reference). Informational.
Output: runs/eval/e071-refroute2/place-v2-rs2/rows.jsonl; summary runs/builder/e071/refroute.json."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

BAR = Path('runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/place-v2-rs2')
OUT = Path('runs/builder/e071'); OUT.mkdir(parents=True, exist_ok=True)
meta = json.load(open(BAR / 'meta.json'))
pin = meta['key']['inner_router']
(OUT / 'pin37.json').write_text(json.dumps(pin, indent=1))
cross = json.load(open('runs/builder/e070/crossings.json'))
boards = sorted(k for k, v in cross.items() if 'clean' in v and not v['clean'])
(OUT / 'boards16.json').write_text(json.dumps(boards))
cmd = ['uv', 'run', 'python', '-m', 'eval.place_suite', 'e071-refroute2', '--source', 'reference',
       '--manifest', 'eval/suites/rs/place-v2-rs2/place-v2-rs2.json', '--pin-spec', str(OUT / 'pin37.json'),
       '--boards', ','.join(boards), '--jobs', '4']
if '--dry' in sys.argv:
    print(' '.join(cmd)); sys.exit(0)
# Fix (step 2): the designers' boards carry their own project rules; keep the starter's rules (input's) and take only
# the designers' part positions, as the placer path does (e2e.input_rules), by wrapping the rs board view.
from eval import rs_cases, e2e, place_suite
_orig = rs_cases.place_view
def _view(path, old_root, dest=None):
    man, root = _orig(path, old_root, dest)
    for bid in man['ids']:
        d = Path(root) / bid
        if (d / 'reference.kicad_pcb').is_file():
            e2e.input_rules(d / 'input.kicad_pcb', d / 'reference.kicad_pcb')
    return man, root
rs_cases.place_view = _view
place_suite.main(cmd[5:])
rows = [json.loads(l) for l in open('runs/eval/e071-refroute2/place-v2-rs2/rows.jsonl')]
res = {}
for r in rows:
    t = r.get('tiers') or {}
    d = t.get('detail') or {}
    res[r['board']] = dict(clean=bool(t.get('clean_pass')), shorts=t.get('T1_shorts'), t2=t.get('T2_legal_completion'),
                           drc=t.get('T3_drc_errors'), opens=(d.get('required_joins') or {}).get('all', 0) -
                           (d.get('required_joins') or {}).get('made', 0), p0=r.get('P0_ok'))
json.dump(res, open(OUT / 'refroute.json', 'w'), indent=1)
print(json.dumps(dict(n=len(res), clean=sum(v['clean'] for v in res.values()))))
