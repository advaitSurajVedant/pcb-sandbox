p = 'router/core/trunk.py'
s = open(p).read()
s = s.replace("c1=0.0, c2=0.0)\n", "c1=0.0, c2=0.0, sv=0.0, fk=0.5)\n", 1)
s = s.replace('"--c1", "--c2"):', '"--c1", "--c2", "--sv", "--fk"):', 1)
s = s.replace('    RP.FAR = int(prm["far"])\n', '    RP.FAR = int(prm["far"])\n    G.SAMENET_VIA = int(prm["sv"])\n', 1)
open(p, 'w').write(s)
