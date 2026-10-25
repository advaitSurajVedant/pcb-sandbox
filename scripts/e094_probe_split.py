"""E094 step 1: import a Freerouting .ses onto the input board and count open connections, power vs signal."""
import os, sys, json, re
sys.path.insert(0, os.getcwd())
from eval import kicad_py
board, ses, out, pw = sys.argv[1:5]
res = kicad_py.run("import-ses", board, ses, out)
print({k: v for k, v in res.items() if k != "ok"})
