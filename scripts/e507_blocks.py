import json,glob
for f in sorted(glob.glob('data/blocks/*.json')):
    d=json.load(open(f));print(f[-21:],d['input'].split('/')[-3],len(d['intra']),len(d['between']))
