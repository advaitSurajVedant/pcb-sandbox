"""DRC error counts of routed boards: e428_drc.py <routed.kicad_pcb>..."""
import sys, json, subprocess, collections, os, tempfile
for p in sys.argv[1:]:
    o = os.path.join(tempfile.gettempdir(), 'e428drc.json')
    subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--severity-error', '--format', 'json', '-o', o, p], capture_output=True)
    d = json.load(open(o))
    print(p.split('/')[-2], len(d['violations']), dict(collections.Counter(v['type'] for v in d['violations'])), 'unconnected', len(d.get('unconnected_items', [])))
