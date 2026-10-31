"""E283 s1: e212_one rows for every dev-v2 board (parallel, foreground)."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
d = json.load(open('data/manifests/dev-v2.json'))
names = [i.split('__', 1)[1] for i in d['ids']]
bad = []

def run(n):
    try:
        r = subprocess.run([sys.executable, 'scripts/e212_one.py', n], capture_output=True, text=True, timeout=500)
        return n, r.returncode, r.stdout.strip()[-80:], r.stderr.strip()[-120:]
    except Exception as e:
        return n, -1, '', str(e)[:100]

with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(run, names))
ok = [r for r in res if r[1] == 0]
print(len(ok), 'ok of', len(res))
for r in res:
    if r[1] != 0:
        bad.append(r)
json.dump(res, open('runs/builder/e283/rows_run.json', 'w'))
for r in bad[:6]:
    print(r[0], r[3][-100:])
