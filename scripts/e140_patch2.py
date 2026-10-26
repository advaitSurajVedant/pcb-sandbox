from pathlib import Path
p = Path("router/fr_keepout/e140_take.py")
s = p.read_text()
s = s.replace("                if n == ln[4]:\n                    continue\n                for s_ in ss:", "                if code[n] == ln[4]:\n                    continue\n                for s_ in ss:")
s = s.replace("weight = {n: conn[n] - lft[n] for n in segs}", "weight = {n: conn[code[n]] - lft[code[n]] for n in segs}")
s = s.replace("    if arm == \"N\" or arm.startswith(\"K\"):\n        rem = set()\n", "    if arm == \"N\" or arm.startswith(\"K\"):\n        rem = set()\n        code = {n: items[n][0].GetNetCode() for n in items}   # autopsy's net id = KiCad net code\n")
s = s.replace("            if ln[4] == n:\n                continue\n            a, c", "            if ln[4] == items[n][0].GetNetCode():\n                continue\n            a, c")
p.write_text(s)
