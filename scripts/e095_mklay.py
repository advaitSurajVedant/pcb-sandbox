s = open("scripts/e095_power.py").read()
s = s.replace('"""E095 step 1:', '"""E095 (router/fr_keepout/powerfirst.py): power nets named by the name rule below (smallest first).\nE095 step 1:', 1)
s = s.replace('POWER = ["/Periphery/+12V", "/Periphery/-12V", "/AVCC", "/AGND", "VCC", "GND"]\n', '')
s = s.replace("import heapq, json, sys, time", "import heapq, json, re, sys, time")
det = '''
_PW = re.compile(r"^([+-]?\\d+(\\.\\d+)?V\\d*|[AD]?(GND|VCC|VDD|VSS|VEE))$", re.I)
_cnt = {}
for _p in board.GetPads():
    _cnt[_p.GetNetname()] = _cnt.get(_p.GetNetname(), 0) + 1
POWER = sorted((n for n in nets if n and _PW.match(n.split("/")[-1]) and _cnt.get(n, 0) >= 2), key=lambda n: _cnt[n])
'''
s = s.replace("\n\ndef cell(x, y):", det + "\n\ndef cell(x, y):", 1)
s = s.replace('print(json.dumps({"time_s"', 'print(json.dumps({"power": POWER, "time_s"')
open("router/fr_keepout/powerfirst_lay.py", "w").write(s)
