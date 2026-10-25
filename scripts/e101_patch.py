import re
p="router/bundle_finish/finish.py"
s=open(p).read()
s=s.replace('''def opens(r):''','''def vkeys(r):
    """Multiset of violations as (rule, sorted object types): the first word of each item description."""
    d = {}
    for v in r.get("violations") or []:
        k = (v["type"], tuple(sorted((i.get("description") or "?").split(" ")[0] for i in v.get("items") or [])))
        d[k] = d.get(k, 0) + 1
    return d


def vdelta(new, old):
    return {"%s|%s" % (k[0], "+".join(k[1])): n - old.get(k, 0) for k, n in new.items() if n > old.get(k, 0)}


def opens(r):''',1)
s=s.replace('''            nc, nu = counts(drc(tmp))
            worse =''','''            rep = drc(tmp)
            nc, nu = counts(rep)
            nk = vkeys(rep)
            worse =''',1)
s=s.replace('''"worse": worse,
                 "unconn": [cu, nu]})''','''"worse": worse,
                 "unconn": [cu, nu], "new_by_obj": vdelta(nk, ck)})''',1)
s=s.replace('''                cur, cu = nc, nu
''','''                cur, cu, ck = nc, nu, nk
''',1)
s=s.replace('''    cur, cu = dict(bc), bu
''','''    cur, cu = dict(bc), bu
    ck = vkeys(base)
''',1)
open(p,"w").write(s)
