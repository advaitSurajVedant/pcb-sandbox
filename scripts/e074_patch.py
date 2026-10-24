import re
p='router/bundle_core/stubs.py'
s=open(p).read()
s=s.replace("def stub(ck, ix, layer, net, P, Q, exempt, step=None, max_exp=6000):","def stub(ck, ix, layer, net, P, Q, exempt, step=None, max_exp=6000, confine=None):")
s=s.replace("            v = okc[k] = _pt_ok(ck, ix, (P[0] + k[0] * step, P[1] + k[1] * step), layer, net, exempt)\n        return v",
"            q = (P[0] + k[0] * step, P[1] + k[1] * step)\n            v = okc[k] = (confine is None or confine(q)) and _pt_ok(ck, ix, q, layer, net, exempt)\n        return v")
s=s.replace("def route2(ck, ix, net, P, Q, via, step=None, max_exp=40000, via_cost=4.0):","def route2(ck, ix, net, P, Q, via, step=None, max_exp=40000, via_cost=4.0, confine=None):")
s=s.replace("            v = okc[key] = _pt_ok(ck, ix, p, ly, net, ex) and all(","            v = okc[key] = (confine is None or confine(p)) and _pt_ok(ck, ix, p, ly, net, ex) and all(")
open(p,'w').write(s)
p='router/bundle_core/draw.py'
s=open(p).read()
s=s.replace('def _probe(ck, ix, c, via, half=True):','def _probe(ck, ix, c, via, half=True, confine=None):')
s=s.replace("a, b, (a, b), step=ck.w + ck.c, max_exp=12000)\n            if poly and len(poly) >= 2:\n                return","a, b, (a, b), step=ck.w + ck.c, max_exp=12000, confine=confine)\n            if poly and len(poly) >= 2:\n                return")
s=s.replace("        res = stubs.route2(ck, ix, c[\"net\"], a, b, via)\n        if not res and half:\n            res = stubs.route2(ck, ix, c[\"net\"], a, b, via, step=(ck.w + ck.c) / 2, max_exp=60000)\n        if res:\n            return res[0]",
"        res = stubs.route2(ck, ix, c[\"net\"], a, b, via, confine=confine)\n        if not res and half:\n            res = stubs.route2(ck, ix, c[\"net\"], a, b, via, step=(ck.w + ck.c) / 2, max_exp=60000, confine=confine)\n        if res:\n            return res[0]")
open(p,'w').write(s)
