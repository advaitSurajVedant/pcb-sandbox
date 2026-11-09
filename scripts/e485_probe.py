import sys, math, pathlib, importlib.util
R = pathlib.Path('/home/advait/pcb-sandbox')
sp = importlib.util.spec_from_file_location('autopsy', R/'tools/autopsy.py'); ap = importlib.util.module_from_spec(sp); sys.modules['autopsy']=ap; sp.loader.exec_module(ap)
b = ap.parse_board(R/'runs/builder/e478/s3/work/B-aleste/input.kicad_pcb'); nm=b['nets']
for n in ['/Clocks & CRTC/KK0','/Clocks & CRTC/KK1','/Clocks & CRTC/KK2']:
    print(n, sorted([(round(p[0],2),round(p[1],2),p[5],p[2],p[3]) for p in b['pads'] if nm[p[7]]==n]))
e = b['edges'][0]
print(min(e[0::2]),max(e[0::2]),min(e[1::2]),max(e[1::2]), len(b['pads']), len(b['edges']), len(e))
