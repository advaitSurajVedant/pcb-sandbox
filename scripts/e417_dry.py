"""E417 dry plan: apply the cut list to the stored v62 plans; print matched counts and dropped runs (must be 6/6 and 7/7)."""
import json, os, sys
sys.path.insert(0, '.')
os.environ["PCB_E417_CUT"] = "data/e417_cut.json"
from router.fr_keepout import trunk_cut as T
cfg = json.load(open("data/e417_cut.json"))
res = {}
for k, ent in cfg.items():
    plan = json.load(open("data/trunks/%s.json" % k))
    runs = T.runs_of(plan['segments'])
    hit = T.match_runs(runs, ent['runs'])
    out = T.apply_list("data/trunks/%s.json" % k)
    new = json.load(open(out))
    gone = {j for i in hit for j in runs[i]['idx']}
    res[ent['board']] = dict(listed=len(ent['runs']), matched=len(hit), nets_ok=sorted(runs[i]['net'] for i in hit) == sorted(r['net'] for r in ent['runs']),
                             segs_before=len(plan['segments']), segs_after=len(new['segments']), segs_dropped=len(gone),
                             only_those=len(plan['segments']) - len(new['segments']) == len(gone))
print(json.dumps(res, indent=1))
