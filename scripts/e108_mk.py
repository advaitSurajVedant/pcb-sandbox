"""One-off: derive router/e108_launch.py from e105_launch.py."""
s = open("router/e105_launch.py").read()
s = s.replace('PCB_E105_FR_TIME="1")', 'PCB_E105_FR_TIME="1", PCB_E108_NO_REROUTE="1")')
s = s.replace("e105", "e108").replace("E105", "E108")
s = s.replace('PCB_E108_FR_TIME', 'PCB_E105_FR_TIME')
open("router/e108_launch.py", "w").write(s)
