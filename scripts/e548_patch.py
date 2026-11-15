p = 'scripts/e548_step1.py'
s = open(p).read()
def rep(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b, 1)
rep("corr = np.zeros((H, W), bool); bnets = set()", "corr = np.zeros((H, W), bool); bnets = set(); BM = []\nVARIANT = os.environ.get('E548_VAR', 'single')")
rep("    corr |= m\n", "    corr |= m; BM.append((set(bd['nets']), m))\n")
rep("or name in bnets or POW", "or (VARIANT == 'single' and name in bnets) or POW")
rep("    L = 0.0\n", "    L = 0.0\n    corr = corr_for(name)\n")
rep("def astar(n, a, c, ratio=MAXRATIO):\n", "def astar(n, a, c, ratio=MAXRATIO):\n    corr = corr_for(nets[n])\n")
rep("POW = re.compile", "def corr_for(name):\n    if VARIANT == 'single': return CORR\n    m = np.zeros((H, W), bool)\n    for ns, bm in BM:\n        if name not in ns: m |= bm\n    return m\n\n\nCORR = corr\nPOW = re.compile")
rep("        seg = np.zeros((H, W), bool); stamp", "        corr = corr_for(nets[n])\n        seg = np.zeros((H, W), bool); stamp")
rep('OUT / "step1.json"', 'OUT / ("step1.json" if VARIANT == "single" else "step1_" + VARIANT + ".json")')
open(p, 'w').write(s)
