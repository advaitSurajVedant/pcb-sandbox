import json, os
R = 'runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2'
print(open(R + '/clock_cb2/router.log').read()[:600])
print(open(R + '/clock_cb2/place/placer.log').read().strip().splitlines()[-1][:900])
print(os.listdir(R + '/clock_cb2/place'))
k = dict((x['board'], x['kept']) for x in json.load(open('runs/builder/e290/s1_boards.json')))
for b in sorted(os.listdir(R)):
    p = R + '/' + b + '/placed.kicad_pcb'
    n = open(p).read().count('(footprint ')
    print(b[:40], n, k.get(b), os.path.getsize(p) // 1000)
