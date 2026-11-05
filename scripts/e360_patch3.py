p = "router/fr_keepout/e360_reserve.py"
s = open(p).read()
s = s.replace("from scipy.ndimage import binary_dilation\n", "")
s = s.replace("        m = binary_dilation(m, structure=np.ones((2 * hq + 1, 2 * hq + 1), bool))\n", """        for ax in (0, 1):   # square dilation by hq cells, separable, numpy only
            o = m.copy()
            for d in range(1, hq + 1):
                if ax == 0:
                    o[d:] |= m[:-d]; o[:-d] |= m[d:]
                else:
                    o[:, d:] |= m[:, :-d]; o[:, :-d] |= m[:, d:]
            m = o
""")
open(p, "w").write(s)
