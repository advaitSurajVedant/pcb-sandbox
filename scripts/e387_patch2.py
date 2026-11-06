p = "scripts/window_clip.py"
s = open(p).read()
s = s.replace("""            if c is None or math.hypot(c[2] - c[0], c[3] - c[1]) < 1e-4:
                b.RemoveNative(t)
                continue""", """            if c is None or math.hypot(c[2] - c[0], c[3] - c[1]) < 1e-4:
                if t.GetNetname() in nets:   # stub of a lifted net ending on the box edge: its end is a fixed terminal
                    for k in (0, 1):
                        x, y = seg[2 * k], seg[2 * k + 1]
                        if on_edge(x, y, B):
                            pins.setdefault((t.GetNetname(), t.GetLayer(), round(x, 2), round(y, 2)), (x, y, t.GetWidth(), t.GetNet()))
                b.RemoveNative(t)
                continue""")
s = s.replace("def clipped_board(", """def on_edge(x, y, B, tol=0.01):
    ins = B[0] - tol <= x <= B[2] + tol and B[1] - tol <= y <= B[3] + tol
    return ins and (min(abs(x - B[0]), abs(x - B[2]), abs(y - B[1]), abs(y - B[3])) <= tol)


def clipped_board(""", 1)
s = s.replace('nets = R3.cut(base_b, lifted, wb)["nets"]', 'nets = R3.cut(base_b, lifted, B)["nets"]   # step 2: lift the whole clip box')
s = s.replace('(OUT / "s1.md")', '(OUT / "s2.md")')
open(p, "w").write(s)
