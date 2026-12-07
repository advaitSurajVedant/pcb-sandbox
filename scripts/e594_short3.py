import re
for f in ['/home/advait/pcb-data/pcbench/avr_frs_shield_avr_frs/unrouted.kicad_pcb']:
    s=open(f).read()
    for m in re.finditer(r'\(footprint [^\n]*\n(?:[^\n]*\n){0,6}?[^\n]*\(at ([-\d. ]+)\)',s):
        pass
    for m in re.finditer(r'\(fp_text reference R16|\(property "Reference" "R16"|"R16"',s):
        j=s.rfind('(footprint',0,m.start()); print(re.search(r'\(at [-\d. ]+\)',s[j:j+600]).group(0)); break
    else: print('R16 not found', s.count('(module'), s.count('(footprint'))
