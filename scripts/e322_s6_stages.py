import importlib.util,json,sys,glob,os
sp=importlib.util.spec_from_file_location('ap','tools/autopsy.py');ap=importlib.util.module_from_spec(sp);sys.modules['ap']=ap;sp.loader.exec_module(ap)
for a in 'TC':
    d=f'runs/builder/e322/{a}'
    inp=d+'/input.kicad_pcb'
    for f in sorted(glob.glob(d+'/stages/*.kicad_pcb')):
        r=ap.autopsy(f,inp)
        print(a,os.path.basename(f),r['opens'],r['classes'],flush=True)
