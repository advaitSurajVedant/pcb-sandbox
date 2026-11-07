---
name: plan-fr-wrapper-lever-needs-bugfix
description: lab.py exp new refuses --lever fr-wrapper without --bugfix (FR frozen); DSN width export that blocks legal pins went in as a bugfix (E413)
metadata:
  type: feedback
---
`lab.py exp new --lever fr-wrapper` exits rc 2 ("Freerouting step is frozen") unless `--bugfix "<what is broken, evidence>"` is given.
**Why:** 11-07 E413 (walled necks) was refused once; DSN export forcing class width 0.508 at 0.25 pads/0.5 pitch where the designer legally necks 0.254 (E230 table) is a hand-off bug, so it went in with --bugfix.
**How to apply:** before exp new on DSN export/import changes, decide bugfix vs `--lever layers`/`time`; check old lessons for scope errors (E231 narrowed whole nets on any tight-pitch board, broke mppt) — scope to autopsy-named pins. Sed on MEMORY.md needs approval: use Edit.
