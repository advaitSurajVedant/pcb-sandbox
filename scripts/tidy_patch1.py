p="router/tidy/straighten.py"
s=open(p).read()
a=s.index("            # grow a chain")
b=s.index("            if pts is None or len(pts) < 3:")
new='''            # grow a chain in both directions through degree-2 unpinned points
            chain = [s0]
            seen.add(s0.uid)
            pts = [s0.a, s0.b]
            for front in (True, False):
                while True:
                    pt = pts[0] if front else pts[-1]
                    k = _key(pt)
                    if k in pinned or len(deg[k]) != 2:
                        break
                    last = chain[0] if front else chain[-1]
                    nxt = [x for x in deg[k] if x is not last]
                    if len(nxt) != 1:
                        break
                    nxt = nxt[0]
                    if nxt.uid in seen or nxt.fixed or nxt.w != s0.w:
                        break
                    seen.add(nxt.uid)
                    far = nxt.b if _key(nxt.a) == k else nxt.a
                    if front:
                        chain.insert(0, nxt); pts.insert(0, far)
                    else:
                        chain.append(nxt); pts.append(far)
'''
s=s[:a]+new+s[b:]
open(p,"w").write(s)
