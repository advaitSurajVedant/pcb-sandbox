"""Count segment+via records per net in core_stage vs out for a step folder: bcvs12_netcopper.py <dir> <net>..."""
import re
import sys


def load(p):
    t = open(p).read()
    names = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', t)}
    cnt = {}
    for m in re.finditer(r'\((segment|via)\s[\s\S]*?\(net (\d+)\)', t):
        k = names.get(int(m.group(2)))
        cnt[k] = cnt.get(k, 0) + 1
    return cnt


d = sys.argv[1]
a = load(d + '/core_stage.kicad_pcb')
b = load(d + '/out.kicad_pcb')
for n in sys.argv[2:]:
    print(n, 'core_stage', a.get(n, 0), 'out', b.get(n, 0))
