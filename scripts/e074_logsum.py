"""usage: e074_logsum.py <tag> : print the key core stats of each board's run.log of runs/builder/e074/<tag>/."""
import glob
import json
import sys

K = ('groups', 'drawn', 'short', 'left_reasons', 'lane_conns', 'direct_conns', 'stub_fail_head', 'stub_fail_tail',
     'walls_off', 'whole_dropped_conns', 'core_total', 'ribbon_conns', 'traffic')
for p in sorted(glob.glob(f"runs/builder/e074/{sys.argv[1]}/*/run.log")):
    for ln in reversed(open(p).read().splitlines()):
        if ln.startswith("{"):
            s = json.loads(ln)
            print(p.split("/")[-2][:30], {k: s.get(k) for k in K})
            break
