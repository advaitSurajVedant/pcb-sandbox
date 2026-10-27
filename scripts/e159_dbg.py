import importlib.util,os
s=importlib.util.spec_from_file_location("ap","tools/autopsy.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
for f in ["~/pcb-data/pcbench/kitspace_PSLab/unrouted.kicad_pcb","/tmp/claude-1000/e155cases/pcbench__kitspace_PSLab/input.kicad_pcb"]:
    b=m.parse_board(os.path.expanduser(f)); pads=b["pads"]
    print(len(pads), sum(1 for p in pads if p[7]), b["bbox"], pads[0])
