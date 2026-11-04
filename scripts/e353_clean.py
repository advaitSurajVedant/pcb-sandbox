import glob, os, sys
n = 0
for arm in sys.argv[1].split(','):
    pat = '/home/advait/pcb-sandbox/runs/builder/e346/lay/work/%s/%s/legs348.jsonl' % (sys.argv[2] if len(sys.argv) > 2 else '*', arm)
    for f in glob.glob(pat):
        os.remove(f)
        n += 1
print('removed', n)
