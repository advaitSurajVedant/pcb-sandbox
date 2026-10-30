p="router/core/spine.py"
s=open(p).read()
s=s.replace("    nrm = np.array([-o[1], o[0]])\n    for Le in DE_LE:","    nrm = np.array([-o[1], o[0]]) if nm == 'A' else np.array([o[1], -o[0]])\n    for Le in DE_LE:",1)
open(p,"w").write(s)
