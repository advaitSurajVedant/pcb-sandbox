import sys, importlib.util
sys.path.insert(0, "router/learn")
import e376_pair_table as t
r = t.board(sys.argv[1])
print(len(r), r[0] if r else None)
