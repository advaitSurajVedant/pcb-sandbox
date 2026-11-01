import importlib.util as u, sys
s = u.spec_from_file_location("r", "scripts/e298_read.py"); m = u.module_from_spec(s); s.loader.exec_module(m)
for b in sys.argv[1:]:
    print(b, m.unc(b), m.bundle(b))
