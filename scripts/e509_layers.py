import json, re, collections, math
d = json.load(open('runs/builder/e509_bundles.json'))
RAW = dict([("Aleste-520EX_aleste", "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb"),
            ("karabas-nano_karabas-nano-revB", "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")])
out = dict()
for b, L in d.items():
    L.sort(key=lambda x: -(x["designer_mm"] or 0))
    x = L[0]
    nets = x["nets"]
    t = open(RAW[b]).read()
    ids = dict((m[2], m[1]) for m in re.finditer(r'\(net (\d+) "?([^")\s]+)"?\)', t))
    want = set(ids[n] for n in nets if n in ids)
    lay = collections.Counter()
    for m in re.finditer(r'\(segment \(start ([\d.-]+) ([\d.-]+)\) \(end ([\d.-]+) ([\d.-]+)\)[^\n]*?\(layer "?([^")\s]+)"?\)[^\n]*?\(net (\d+)\)', t):
        if m[6] in want:
            lay[m[5]] += math.hypot(float(m[3]) - float(m[1]), float(m[4]) - float(m[2]))
    print(b[:8], len(want), len(nets), dict((k, round(v)) for k, v in lay.items()))
    out[b] = dict(nets=nets, layer=lay.most_common(1)[0][0] if lay else None, a=x["a"], b=x["b"])
json.dump(out, open('runs/builder/e509/picks.json', 'w'), indent=1)
