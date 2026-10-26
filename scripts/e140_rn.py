import sys, importlib.util
s = importlib.util.spec_from_file_location("a", "tools/autopsy.py"); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
for f in sys.argv[1:]:
    print(f[-60:], len(A.ratsnest(A.parse_board(f))))
