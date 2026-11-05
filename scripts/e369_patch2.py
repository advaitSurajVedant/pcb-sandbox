f = "router/fr_keepout/plan_live.py"
s = open(f).read()
a = s.index("    if os.environ.get(\"PCB_E369_DES\"):")
b = s.index("    env[\"E359_LAYCAP\"]")
s = s[:a] + '    env["E369_INPUT"] = "1"   # lay reads the input board only: straight pin-to-pin legs, plain layer rule (E349 idea)\n' + s[b:]
s = s.replace("    K = int(os.environ[\"PCB_E369_K\"]);", "    for _v in FORBIDDEN:\n        if os.environ.get(_v):\n            raise RuntimeError(f\"{_v} is set: the route path may not read a designer board\")\n    K = int(os.environ[\"PCB_E369_K\"]);", 1)
s = s.replace("def arm_env():", "FORBIDDEN = (\"E337_DES\", \"E337_ORACLE\", \"E338_REPLAY\", \"PCB_E369_DES\")\n\n\ndef arm_env():", 1)
s = s.replace("    return dict(m.ARMS[\"RESF\"])", "    a = dict(m.ARMS[\"RESF\"])\n    for _v in FORBIDDEN:\n        a.pop(_v, None)\n    return a")
open(f, "w").write(s)
