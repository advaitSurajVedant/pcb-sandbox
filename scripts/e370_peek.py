import json, collections, os
r = [json.loads(l) for l in open('runs/builder/e365/rows.jsonl')]
print(collections.Counter((x['board'], x['status']) for x in r))
print(sorted(set(x['arm'] for x in r)))
print(len(os.listdir('data/boards')), os.listdir('data/boards')[:3])
print(os.listdir('data/features')[:3])
