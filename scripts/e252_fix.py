p = "router/finish/own_finisher.py"
s = open(p).read()
for a in ("f1", "f2", "f3"):
    s = s.replace(", " + a + " = _batch", ", _ = _batch")
open(p, "w").write(s)
