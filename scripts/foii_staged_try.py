import sys
sys.path.insert(0, ".")
from router.fr_keepout import staged
d = "runs/builder/grouping-model/step4/p2/mppt-on/fr-work/"
t = open(d + "board.dsn").read()
s = open(d + "board.ses").read()
k = {"/MCU/SPI1_MISO", "/MCU/SPI1_MOSI", "+12V"}
o = staged.only_nets(t, k)
print(o.count("(net "), t.count("(net "))
i = o.find("(class")
print(o[i:i + 200])
w = staged.fixed_wiring(s)
print(len(w.splitlines()), w.splitlines()[0][:150])
m = staged.merge_ses(s, s)
print(len(s), len(m))
