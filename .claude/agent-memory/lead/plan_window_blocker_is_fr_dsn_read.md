---
name: plan_window_blocker_is_fr_dsn_read
description: E385 s4 window re-route 2/12 whole; FR starts with 125-216 unrouted nets on untouched DSNs vs KiCad 14 → extend once to diagnose our DSN export before judging window routing
metadata:
  type: project
---
E385 (11-05) s3/s4: windows failed not on the window but on Freerouting's read of our DSN: Aleste 125, karabas-nano 216, PSLab 160 unrouted nets at start (+~50 load warnings) where KiCad DRC finds 14 opens. Extended once (+2): s7 class table of the gap and fix (pcb-pf3ax), s8 re-try 12 windows at 8/12.

**Why:** any plan that hands FR existing copper (windows, pre-laid trunks E216/E322/E329) inherits these false opens; the cost was hidden behind "FR spends time on other nets".
**How to apply:** before a step that gives FR pre-routed copper, compare FR's start unrouted count with KiCad's on the untouched board (5-min check). Related: [[plan_fixed_copper_lesson_repeated_e216_e322]], [[plan_window_reroute_putback_gate]]. lab.py exp budget takes --add N --why (not --why-budget).
