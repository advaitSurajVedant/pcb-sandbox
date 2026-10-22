import json, glob, re
d = json.load(open('router/candidates/fr-keepout.json'))
print(d['version'], d['command'])
for tag in ('v40-e11-r1', 'v37-e10-r2'):
    for f in glob.glob(f'runs/eval/fr-keepout@{tag}/dev-v2-rs2/*Hort*/s0/candidate.log'):
        print('==', tag)
        for l in open(f):
            if re.search(r'dangling|retry|fallback|starved|opens', l):
                print(l.rstrip()[:230])
