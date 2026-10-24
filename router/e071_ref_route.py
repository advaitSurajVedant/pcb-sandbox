"""E071 step 1 part B: route the designers' placements (reference) of the 16 unclean place-v2 boards with the bar
run's router (pin37, 300 s). Wraps eval.place_suite (source reference). Informational.
Output: runs/eval/e071-refroute4/place-v2-rs2/rows.jsonl; summary runs/builder/e071/refroute4.json."""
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
cmd = ['uv', 'run', 'python', '-m', 'eval.place_suite', 'e071-refroute4', '--source', 'reference',
       '--manifest', 'eval/suites/rs/place-v2-rs2/place-v2-rs2.json', '--pin-spec', str(OUT / 'pin37.json'),
       '--boards', ','.join(boards), '--jobs', '4']
from eval import rs_cases, e2e, place_suite
# The designers' boards carry their own project rules; keep the starter's rules (input's) and take only the designers'
# part positions (e2e.input_rules). Applied AFTER place_suite's sha256 check (which would flag the rewritten files),
# before any routing: wrap changed_files.
_orig = place_suite.changed_files
STAT = dict(bad=0, applied=0)
def _changed(man, boards_root, ids):
    bad = _orig(man, boards_root, ids)
    STAT['bad'] = len(bad)
    if bad:
        return bad
    for bid in ids:
        d = Path(boards_root) / bid
        if (d / 'reference.kicad_pcb').is_file():
            e2e.input_rules(d / 'input.kicad_pcb', d / 'reference.kicad_pcb')
            STAT['applied'] += 1
    return []
place_suite.changed_files = _changed
if '--dry' in sys.argv:
    man, root = rs_cases.place_view(cmd[cmd.index('--manifest') + 1], place_suite.BOARDS, None)
    ids = [b for b in man['ids'] if b in boards]
    _changed(man, root, ids)
    print(json.dumps(dict(boards=len(ids), bad=STAT['bad'], applied=STAT['applied'])))
    sys.exit(0)
place_suite.main(cmd[5:])
rows = [json.loads(l) for l in open('runs/eval/e071-refroute4/place-v2-rs2/rows.jsonl')]
res = {}
for r in rows:
    t = r.get('tiers') or {}
    d = t.get('detail') or {}
    res[r['board']] = dict(clean=bool(t.get('clean_pass')), shorts=t.get('T1_shorts'), t2=t.get('T2_legal_completion'),
                           drc=t.get('T3_drc_errors'), opens=(d.get('required_joins') or {}).get('all', 0) -
                           (d.get('required_joins') or {}).get('made', 0), p0=r.get('P0_ok'))
json.dump(res, open(OUT / 'refroute4.json', 'w'), indent=1)
print(json.dumps(dict(n=len(res), clean=sum(v['clean'] for v in res.values()))))
