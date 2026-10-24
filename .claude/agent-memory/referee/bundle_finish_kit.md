---
name: bundle-finish-kit
description: pcb-hbcm (E066 bundle-finish-v1 screen) launched 10-24 01:47, job e11-bf1-screen-20261024-014721; kit runs/referee/pcb-hbcm; NEXT = read steps
metadata:
  type: project
---
Kit = copy of pcb-yca1 (sed bundle-core -> bundle-finish) in runs/referee/pcb-hbcm/, router commit 10b45469, frozen.sha256 written.
stop_check.py CHANGED to E066's rule: stop after r1 iff NO board outside v40's 45 is clean, or any T0/T1 failure
(a lost board does NOT stop). Gain rule: >=1 more large or >=2 more boards clean in every run, none lost of v40's 45, no T0/T1.
Verdict needs BUNDLE_FINISH lines (candidate.log) for every board that changed clean/unclean vs v40; read_core.py is the
yca1 copy and has NOT been adapted (its share/core fields are bundle-core-specific): check it before use.
**NEXT:** poll `tools/gpu-run --status`; when r1 folder exists: sha256sum -c frozen.sha256, stop_check.py, then bare --stop or let run;
verdict via `python3 tools/lab.py exp verdict E066 ...`, evaluated line, report in scoreboard/reports/.
