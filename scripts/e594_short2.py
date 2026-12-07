import re,glob,sys
base='/home/advait/pcb-sandbox/runs/e593/out/avr_frs_shield_avr_frs/PIN-DES-ch0.7/'
for f in glob.glob(base+'in/*.kicad_pcb')+[base+'placed.kicad_pcb']:
    s=open(f).read()
    print(f[-40:], len(s))
    for m in re.finditer(r'\(gr_text "14 Mar[^\n]*\n[^\n]*\n?[^\n]*',s): print(' text',m.group(0)[:200].replace('\n',' '))
    for m in re.finditer(r'\(property "Reference" "R16"[^\n]*',s): print(' ',m.group(0))
    i=s.find('"R16"')
    j=s.rfind('(footprint',0,i); print(' fp',s[j:j+260].replace('\n',' '))
