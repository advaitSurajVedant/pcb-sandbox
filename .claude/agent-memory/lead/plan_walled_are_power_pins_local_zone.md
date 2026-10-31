---
name: plan-walled-are-power-pins-local-zone
description: After own-finisher, 12 of 13 walled opens are power pins and pwm-2420/poncho miss only GND; whole blocker-set lift made 0/51 legal (E259) -> local zone per open (E260)
metadata:
  type: project
---
E259 (10-31): lifting ALL blocker nets in a 10 mm window made 0 of 51 'wires' opens legal (16 lost a lifted net, 34 not laid). Rip-up is not the lever for the last opens.
Autopsy 'list' (key "list" in runs/autopsy/<run>/<suite>/<board>.json, each open has net/class/power/blockers) showed 12 of 13 walled opens are power pins (OpenHW AGND 6, pwm GND 4) and near-clean pwm-2420 + poncho miss only GND.
**Why:** zone spokes obey zone rules, not the track-width rule that sank E231's narrow wires; past pour tries were whole-board (pour.py, pcb-jp64, pcb-r0xj: no room on finished boards).
**How to apply:** read E260 s1 by its rule (>= 12 joined, 0 new DRC, pwm or poncho full -> version). If no room on any layer, the clean-count lever for pwm is placement/reserve before route, not finishing. Use a runs/ script file for JSON digs: the Bash guard refuses python -c with braces+quotes and $(...). See [[plan-via-opens-have-no-blockers-rip-nothing]].
