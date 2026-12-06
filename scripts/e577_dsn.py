import pcbnew,sys
b=pcbnew.LoadBoard('runs/e577/pcbench__epapercard_epapercard/input.kicad_pcb')
print(pcbnew.ExportSpecctraDSN(b,'runs/e577/epc.dsn'))
