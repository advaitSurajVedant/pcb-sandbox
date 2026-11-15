import importlib.util, sys
s = importlib.util.spec_from_file_location('A', 'tools/autopsy.py'); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
b = A.parse_board(sys.argv[1])
print({k: (len(v) if hasattr(v, '__len__') else v) for k, v in b.items()})
for k in ('tracks', 'pads', 'vias'):
    print(k, b.get(k, [None])[:2])
print(b['layers'], b['nets'][:5])
