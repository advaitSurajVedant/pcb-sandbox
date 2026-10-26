import re, json
B = "/home/advait/pcb-sandbox/runs/builder/e128/"
def op(f):
    s = set()
    for l in open(B + f):
        m = re.match(r"\s+(free|via|wires|walled)\s+(\S+).*at (\[[^\]]*\])", l)
        if m:
            s.add((m.group(1), m.group(2), m.group(3)))
    return s
a = op("fr-work_p2-out-0.kicad_pcb.txt"); b = op("fr-work_p2-out-1.kicad_pcb.txt"); c = op("routed.kicad_pcb.txt")
fr = lambda s: {x for x in s if x[0] == "free"}
fa, fb, fc = fr(a), fr(b), fr(c)
print(len(a), len(b), len(c), "free", len(fa), len(fb), len(fc), "final in p2-1:", len(fc & fb), "in p2-0:", len(fc & fa), "new at end:", len(fc - fb))
