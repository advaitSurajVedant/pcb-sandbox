import importlib.util, json
sp=importlib.util.spec_from_file_location('a','tools/autopsy.py');au=importlib.util.module_from_spec(sp);sp.loader.exec_module(au)
w='runs/builder/e204/chk/kitspace_PSLab-oracle/'
b=au.parse_board(w+'input.kicad_pcb')
d=json.load(open(w+'drc_merged.json'))
for v in d['violations']:
    if v['type']=='clearance':
        print(v['description'][-12:], [(i['description'][:30], i['pos']) for i in v['items']])
        for p in b['pads']:
            if abs(p[0]-v['items'][0]['pos']['x'])<1.5 and abs(p[1]-v['items'][0]['pos']['y'])<1.5: print('  pad',p, b['nets'][p[7]])
        break
