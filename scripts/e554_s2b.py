import re,glob,sys
sys.path.insert(0,'.')
from eval import sexpr
p=glob.glob('data/boards/pcbench__pwm-2420-lus_pwm-2420-lus/*.kicad_pcb')[0]
t=sexpr.parse_file(p)
for n in sexpr.children(t,'net'): 
    if len(n)>2 and n[2] in('GND','+3V3'): print(n[1],n[2])
