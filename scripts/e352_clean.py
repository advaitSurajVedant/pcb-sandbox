import glob, os
n = 0
for f in glob.glob('/home/advait/pcb-sandbox/runs/builder/e346/lay/work/*/S[FR]/legs348.jsonl'):
    os.remove(f)
    n += 1
print('removed', n)
