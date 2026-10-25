import importlib.util,sys,glob
spec=importlib.util.spec_from_file_location('l','router/e099_launch.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
ap=m.autopsy_mod()
for p in sorted(glob.glob(str(m.DATA/'karabas-nano_*'/'unrouted.kicad_pcb'))):
    print(p.split('/')[-2],m.e13_budget(ap,p))
