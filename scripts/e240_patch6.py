p = "router/core/spine.py"
s = open(p).read()
s = s.replace("                    global ESC\n", "", 1)
s = s.replace("        la = ESC + max(spread - hw, 0.0) + 1.0   # pins go straight out ESC mm, then at <= 45 deg into the ribbon\n        global FUNNEL\n", "        global FUNNEL, ESC\n        la = 3.0\n", 1)
open(p, "w").write(s)
