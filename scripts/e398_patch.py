p = 'scripts/e398_cross.py'
s = open(p).read()
s = s.replace("/ (n1 * n2) < 0.02", "/ (n1 * n2) < 0.15")
s = s.replace("order = sorted(range(len(runs)), key=lambda i: -runs[i]['cross'])", "order = sorted(range(len(runs)), key=lambda i: (-runs[i]['cross'], -runs[i]['len']))")
s = s.replace("""            top = {i for i in range(N) if runs[i]['cross'] >= thr}
            c = sum(h['run'] in top for h in hit)""", """            c = sum(h['run'] in top for h in hit)
            co = len({h['open'] for h in hit if h['run'] in top})""")
s = s.replace("md.append('| %d | %d | %d | %d | %.0f |' % (pct, len(top), c, len(top & blockruns), sum(runs[i]['len'] for i in top)))", "md.append('| %d | %d | %d (opens %d/%d) | %d | %.0f |' % (pct, len(top), c, co, nop, len(top & blockruns), sum(runs[i]['len'] for i in top)))")
s = s.replace("'caught': c,", "'caught': c, 'opens': co,")
s = s.replace("        N = len(runs)\n", "        N = len(runs)\n        nop = len({h['open'] for h in hit})\n")
s = s.replace("print(b[9:30], v['runs'], round(v['trunk_mm']), [(c['pct'], c['caught'], c['mm']) for c in v['cuts']])", "print(b[9:30], v['runs'], round(v['trunk_mm']), len({h['open'] for h in v['hits']}), [(c['pct'], c['opens'], c['caught'], c['mm']) for c in v['cuts']])")
open(p, 'w').write(s)
