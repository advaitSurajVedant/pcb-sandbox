import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
for n in b.GetNetsByName():
    s = str(n)
    if "A13" in s or "RD4" in s or "A14" in s: print(s)
