import re, json, subprocess
W = 'runs/builder/e526/job/work/'
A = 'runs/builder/e526/aut/'


def segs(p):
    t = open(p).read()
    s = set(re.findall(r'\(segment\s+\(start ([\d.\-]+) ([\d.\-]+)\)\s+\(end ([\d.\-]+) ([\d.\-]+)\)', t))
    v = set(re.findall(r'\(via\s+\(at ([\d.\-]+) ([\d.\-]+)\)', t))
    return s, v


S = [segs(W + 's%d-notrunk/routed.kicad_pcb' % i) for i in range(3)]
print('counts', [(len(a), len(b)) for a, b in S])
print('seg symdiff 0v1', len(S[0][0] ^ S[1][0]), '0v2', len(S[0][0] ^ S[2][0]),
      'via symdiff', len(S[0][1] ^ S[1][1]), len(S[0][1] ^ S[2][1]))
for i in range(3):
    p = A + 'n%d.json' % i
    try:
        lines = [l.split() for l in open(p) if re.match(r'  (wires|via|free|walled) ', l)]
    except FileNotFoundError:
        continue
    print(i, sorted((l[0], l[1]) for l in lines))
