"""python scripts/e352_drc.py <board-dir-name-part> [arm]: clearance violations of the lay with items and positions (<=12 lines)"""
import sys, os, glob, json, subprocess
os.chdir('/home/advait/pcb-sandbox')
key = sys.argv[1]; arm = sys.argv[2] if len(sys.argv) > 2 else 'SR'
b = glob.glob('runs/builder/e346/lay/work/*' + key + '*')[0]
js = os.environ.get('TMPDIR', '/tmp') + '/drc_d.json'
subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', js, b + '/' + arm + '/lay.kicad_pcb'], capture_output=True, timeout=300)
v = [x for x in json.load(open(js))['violations'] if x['type'] == 'clearance']
for x in v[:12]:
    print(x['description'][:90], '|', [(i['description'][:45], round(i['pos']['x'], 2), round(i['pos']['y'], 2)) for i in x['items']])
