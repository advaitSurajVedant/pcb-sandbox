"""Summarize DRC json: counts by type, and items of one type. Usage: drc_items.py report.json [type]"""
import json
import sys
import collections

d = json.load(open(sys.argv[1]))
print(dict(collections.Counter(v['type'] for v in d['violations'])))
if len(sys.argv) > 2:
    for v in d['violations']:
        if v['type'] == sys.argv[2]:
            print(v['severity'], v['description'][:70])
            for i in v['items']:
                print('   ', i['description'][:80], i['pos'])
