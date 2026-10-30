"""E247: why_not records the blocking object (LAST_HIT) and the literal fail reason carries it."""
p = "router/core/guided.py"
s = open(p).read()
s = s.replace("""            global LAST_NET
            LAST_NET = onet
            return "wire\"""", """            global LAST_NET, LAST_HIT
            LAST_NET = onet
            bb = osh.GetBoundingBox()
            LAST_HIT = (onet, olay, bb.GetCenter().x / MM, bb.GetCenter().y / MM, bb.GetWidth() / MM, bb.GetHeight() / MM)
            return "wire\"""", 1)
s = s.replace("""                    dwhy = "%s@%s" % (wn_, ly)
""", """                    dwhy = "%s@%s" % (wn_, ly)
                    if wn_ == "wire":
                        dwhy += "|%s|%s|%.2f,%.2f|%.2fx%.2f" % (LAST_HIT[0], LAST_HIT[1], LAST_HIT[2], LAST_HIT[3], LAST_HIT[4], LAST_HIT[5])
""", 1)
s = s.replace("""LAST_NET = None
""", """LAST_NET = None
LAST_HIT = None
""", 1)
open(p, "w").write(s)
