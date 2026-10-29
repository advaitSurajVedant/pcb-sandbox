"""usage: e214_drc.py <routed> <input> : kicad-cli DRC errors+warnings by type, routed vs input, and new (by type+position)"""
import json, subprocess, sys, collections, os
def drc(b):
    o = b + '.drc.json'
    subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-all', '--output', o, b], capture_output=True, timeout=900)
    return json.load(open(o))['violations']
a, b = drc(sys.argv[1]), drc(sys.argv[2])
key = lambda v: (v['type'], tuple(sorted((round(i['pos']['x'], 1), round(i['pos']['y'], 1)) for i in v.get('items', []))))
kb = collections.Counter(key(v) for v in b)
new = [v for v in a if kb[key(v)] == 0]
print('out', dict(collections.Counter(v['type'] for v in a)))
print('in ', dict(collections.Counter(v['type'] for v in b)))
print('new', dict(collections.Counter(v['type'] for v in new)))
