import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
j = json.load(open(sys.argv[1]))
b = A.parse_board(j["designer"])
names = sorted({b["nets"][p[7]] for p in b["pads"] if p[7]})
print(len(names), len(b["pads"]), [n for n in names if not A._is_power(n)][:6], A.POWER_RX.pattern[:150])
