p = "router/fr_keepout/rules.py"
s = open(p).read()
old = "    return margin_dsn(new, margin_mm), {\"fired\": True, \"margin_mm\": margin_mm, **info}"
assert old in s
s = s.replace(old, "    if not margin_mm:  # E513: rings only, no margin\n        return new, {\"fired\": True, \"margin_mm\": 0.0, **info}\n" + old)
open(p, "w").write(s)
p = "router/fr_keepout/__main__.py"
s = open(p).read()
a = '    if os.environ.get("PCB_E506_PAD") == "1":  # E506'
assert a in s
s = s.replace(a, '    if os.environ.get("PCB_E513") == "1":  # E513 (default off): pad rings only (no margin) where the E508 ring check fires\n        text, info["e513"] = board_rules.e508_scoped(text, sexpr.parse_file(inp), margin_mm=0.0)\n' + a, 1)
open(p, "w").write(s)

# launcher
s = open("router/e508s4_launch.py").read()
s = s.replace("E508 step 4", "E513").replace("runs/builder/e508s4", "runs/builder/e513").replace("runs/builder/e508/", "runs/builder/e513/")
s = s.replace('"scoped": {"PCB_E508": "1"}', '"rings": {"PCB_E513": "1"}').replace('"PCB_E508")', '"PCB_E508", "PCB_E513")').replace('exp="E508s4"', 'exp="E513"')
open("router/e513_launch.py", "w").write(s)
