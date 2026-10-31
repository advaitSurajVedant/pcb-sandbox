s = open("/home/advait/pcb-sandbox/scripts/e273_d1.py").read()
open("/home/advait/pcb-sandbox/scripts/e273_lib.py", "w").write(s[:s.index("def one_side")])
