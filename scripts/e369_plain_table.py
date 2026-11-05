import json, os, sys
sys.path.insert(0, ".")
for l in open('runs/builder/e369/plain/rows.jsonl'):
    r = json.loads(l)
    print(r['board'][:12], r['arm'], r.get('kept_mm'), r.get('designer_mm'), r.get('secs'), r.get('pick'), r.get('var_secs'), r.get('own_sbs'), r.get('wires'), r.get('groups_laid'))
os.environ["E337_DES"] = "x"; os.environ["PCB_E369_K"] = "2"
from router.fr_keepout import plan_live
try:
    plan_live.make('a', os.environ.get("TMPDIR", "/tmp") + '/x', 10)
except RuntimeError as e:
    print('guard:', e)
