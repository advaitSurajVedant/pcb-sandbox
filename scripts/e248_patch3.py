p='router/core/spine.py'
s=open(p).read()
s=s.replace("""            same = ga == gb
            if same and (not E248 or sa[0] == sb[0]):
                continue""","""            same = ga == gb
            if E248 and bd[sa[0]]["nets"][0] == bd[sb[0]]["nets"][0]:
                continue    # one net's own wires may touch
            if same and (not E248 or sa[0] == sb[0]):
                continue""",1)
open(p,'w').write(s)
